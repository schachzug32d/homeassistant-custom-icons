"""Aufgabe 3: Energiebilanz auf Stundenbasis (Bestand vs. Bestand + Zusatzsystem).

Prioritäten (entspricht dem Steuerkonzept in docs/steuerung.md):
  Überschuss:  1. Hauslast  2. Sungrow-Speicher  3. Garagen-PV (DC) -> Victron-Speicher
               4. AC-Überschuss -> Victron-Speicher (Lader)  5. Einspeisung
  Defizit:     1. Garagen-PV über Victron-WR  2. Victron-Speicher  3. Sungrow-Speicher  4. Netz
Grenzen: Leistungen je Stunde (kWh/h = kW), Victron-WR-Leistung gemeinsam für Garagen-PV und
Batterieentladung, kein Netzladen. Leerlauf Victron + Heizung werden als Zusatzlast gerechnet.
Stundenauflösung unterschätzt Lastspitzen -> Eigenverbrauch eher leicht überschätzt.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .common import anzahl_jahre, load_config, load_pvgis
from . import eauto, lastprofil


@dataclass
class Szenario:
    name: str
    victron_kwh: float = 0.0          # nutzbare Energie Na-Speicher (DC)
    garage_kwp: float = 0.0
    garage_variante: str | None = None
    mit_victron: bool = False          # WR vorhanden (Leerlauf, Wirkungsgrade)


def eingangsdaten(cfg: dict, jahr: int) -> pd.DataFrame:
    b = cfg["bestand"]
    ost = load_pvgis(b["pvgis_ost"])["p_kw"]
    west = load_pvgis(b["pvgis_west"])["p_kw"]
    balkon = load_pvgis(b["balkon_pvgis"])["p_kw"] * b["balkon_kwp"]
    df = pd.DataFrame({
        "pv_haupt": (ost * b["pv_hauptdach_kwp_ost"] + west * b["pv_hauptdach_kwp_west"])
        .clip(upper=b["sungrow_ac_max_W"] / 1000),
        "pv_balkon": balkon.clip(upper=b["balkon_ac_max_W"] / 1000),
    })
    for key, var in cfg["varianten_garage"].items():
        df["g_" + key] = sum(load_pvgis(n)["p_kw"] for n in var["pvgis"]) / len(var["pvgis"])
    df = df[df.index.year == jahr]
    L = cfg["last"]
    if L["quelle"] == "platzhalter":
        df["last"] = lastprofil.platzhalter(df.index, L["jahresverbrauch_kwh"],
                                            L["ev_jahresverbrauch_kwh"], L["ev_ladestunden"])
    else:
        mess = lastprofil.load_ha_csv(L["ha_csv"], L.get("ha_entity"))
        df["last"] = lastprofil.auf_jahr_abbilden(mess, df.index)
    return df


def simuliere(cfg: dict, df: pd.DataFrame, sz: Szenario, heizung_kw: pd.Series | None = None) -> pd.DataFrame:
    b, s = cfg["bestand"], cfg["simulation"]
    wr = cfg["wechselrichter"][cfg["gewaehlter_wr"]]
    cap_sg = b["sungrow_speicher_kwh"] * (b["sungrow_soc_max"] - b["sungrow_soc_min"])
    p_sg = b["sungrow_p_bat_max_W"] / 1000
    eta_sg_c, eta_sg_d = b["sungrow_eta_laden"], b["sungrow_eta_entladen"]
    cap_v = sz.victron_kwh
    eta_b = np.sqrt(s["eta_batterie_na"])            # je Richtung
    p_inv = min(wr["p_ac_dauer_W"], wr.get("p_ac_begrenzt_VA", 1e9)) / 1000
    p_lad = wr.get("lader_A", 0) * 52 / 1000 if sz.mit_victron else 0.0   # ~52 V Mittel
    eta_inv, eta_lad, eta_mppt = wr["eta_wr"], wr["eta_lader"], cfg["mppt_eta"]
    leerlauf = wr["leerlauf_W"] / 1000 if (sz.mit_victron and s["leerlauf_einrechnen"]) else 0.0

    last = df["last"].to_numpy().copy()
    if sz.mit_victron:
        last = last + leerlauf
        if heizung_kw is not None and s["heizung_einrechnen"] and cap_v > 0:
            last = last + heizung_kw.reindex(df.index).fillna(0).to_numpy()
    pv_ac = (df["pv_haupt"] + df["pv_balkon"]).to_numpy()
    g_dc = (df["g_" + sz.garage_variante].to_numpy() * sz.garage_kwp / eta_inv  # PVGIS enthält WR-Verluste
            if sz.garage_variante and sz.garage_kwp else np.zeros(len(df)))

    n = len(df)
    res = {k: np.zeros(n) for k in ("bezug", "einsp", "sg_lad", "sg_ent", "v_lad_ac", "v_lad_dc",
                                     "v_ent_dc", "g_ac", "soc_sg", "soc_v", "abgeregelt",
                                     "ev", "ev_pv", "ev_netz_direkt", "ev_offen")}
    e = cfg.get("eauto", {})
    ev_an = bool(e.get("aktiv"))
    if ev_an:
        ev_neu = eauto.tagesbedarf(e, df.index)
        ev_home = eauto.zuhause(e, df.index)
        ev_abend = eauto.ladefenster_abends(e, df.index)
        ev_pv_modus = e["strategie"] == "pv_ueberschuss"
        ev_speicher = e["speicher_duerfen_auto_laden"]
        ev_vor_speicher = e.get("ueberschuss_vor_hausspeicher", True)
    ev_d, ev_not = 0.0, False
    soc_sg, soc_v = cap_sg * 0.5, cap_v * 0.5
    reihenfolge = (["victron", "sungrow"] if s.get("prioritaet_entladen", "victron") == "victron"
                   else ["sungrow", "victron"])
    for i in range(n):
        net = pv_ac[i] - last[i]
        g = g_dc[i]
        inv_frei = p_inv
        ev_direkt = 0.0                      # E-Auto-Last, die an den Speichern vorbei aus dem Netz kommt
        if ev_an:
            ev_d += ev_neu[i]
            ev = 0.0
            if ev_home[i] and ev_d > 1e-9:
                if ev_pv_modus:
                    if ev_vor_speicher and net >= e["p_min_kw"]:   # Überschussladen vor den Hausspeichern
                        ev = min(net, e["p_max_kw"], ev_d)
                        res["ev_pv"][i] = ev
                    elif ev_vor_speicher or net < e["p_min_kw"]:
                        if ev_d > e["puffer_max_kwh"]:
                            ev_not = True
                        if ev_not and ev_abend[i]:
                            ev = min(e["p_min_kw"], ev_d)
                        if ev_d <= e["puffer_max_kwh"] / 2:
                            ev_not = False
                elif ev_abend[i]:
                    ev = min(e["p_abends_kw"], ev_d)
            ev_d -= ev
            res["ev"][i] = ev
            res["ev_offen"][i] = ev_d
            if ev > 0 and not res["ev_pv"][i]:
                # Feste Ladelast: PV deckt zuerst; den Rest Speicher (falls erlaubt) oder direkt Netz
                pv_anteil = min(ev, max(net, 0.0))
                rest = ev - pv_anteil
                net -= pv_anteil
                if ev_speicher:
                    net -= rest
                else:
                    ev_direkt = rest
            else:
                net -= ev
        # 1) Garagen-PV deckt Defizit über Victron-WR
        if net < 0 and g > 0:
            ac = min(g * eta_inv, -net, inv_frei)
            g -= ac / eta_inv; net += ac; inv_frei -= ac; res["g_ac"][i] += ac
        if net > 0:
            # 2) Sungrow-Speicher
            c = min(net, p_sg, (cap_sg - soc_sg) / eta_sg_c)
            soc_sg += c * eta_sg_c; net -= c; res["sg_lad"][i] = c
            # 2b) E-Auto-Überschussladen NACH dem Sungrow-Speicher (falls so eingestellt)
            if (ev_an and ev_pv_modus and not ev_vor_speicher and ev_home[i]
                    and ev_d > 1e-9 and net >= e["p_min_kw"]):
                ev = min(net, e["p_max_kw"], ev_d)
                ev_d -= ev; net -= ev
                res["ev"][i] += ev; res["ev_pv"][i] += ev; res["ev_offen"][i] = ev_d
        # 3) Garagen-PV DC -> Victron-Speicher
        if g > 0 and cap_v > 0:
            c = min(g * eta_mppt, (cap_v - soc_v) / eta_b)
            soc_v += c * eta_b; g -= c / eta_mppt; res["v_lad_dc"][i] = c
        if net > 0 and cap_v > 0 and p_lad > 0:
            # 4) AC-Überschuss -> Victron (Lader, teilt sich die WR-Leistung)
            c = min(net, p_lad, inv_frei, (cap_v - soc_v) / (eta_b * eta_lad))
            soc_v += c * eta_lad * eta_b; net -= c; inv_frei -= c; res["v_lad_ac"][i] = c
        # Rest Garagen-PV -> einspeisen (sofern erlaubt) sonst abregeln
        if g > 0:
            if s["garage_einspeisung_erlaubt"]:
                ac = min(g * eta_inv, inv_frei); inv_frei -= ac; net += ac; res["g_ac"][i] += ac
                res["abgeregelt"][i] = g - ac / eta_inv
            else:
                res["abgeregelt"][i] = g
        if net < 0:
            # 5/6) Entladen: Reihenfolge laut simulation.prioritaet_entladen (Default victron)
            for wer in reihenfolge:
                if wer == "victron" and cap_v > 0:
                    d_ac = min(-net, inv_frei, soc_v * eta_b * eta_inv)
                    soc_v -= d_ac / (eta_b * eta_inv); net += d_ac; inv_frei -= d_ac
                    res["v_ent_dc"][i] = d_ac / eta_inv
                elif wer == "sungrow":
                    d = min(-net, p_sg, soc_sg * eta_sg_d)
                    soc_sg -= d / eta_sg_d; net += d; res["sg_ent"][i] = d
        res["bezug"][i] = max(0.0, -net) + ev_direkt
        res["ev_netz_direkt"][i] = ev_direkt
        res["einsp"][i] = max(0.0, net)
        res["soc_sg"][i], res["soc_v"][i] = soc_sg, soc_v
    out = pd.DataFrame(res, index=df.index)
    out["last"] = last + out["ev"].to_numpy()
    out["hauslast"] = last
    out["pv_ac"] = pv_ac
    out["garage_dc"] = g_dc
    return out


def monatsbilanz(r: pd.DataFrame) -> pd.DataFrame:
    m = r.groupby(r.index.month)[["last", "bezug", "einsp", "v_ent_dc", "v_lad_dc", "v_lad_ac"]].sum()
    m["autarkie"] = 1 - m["bezug"] / m["last"]
    return m


def szenarien(cfg: dict, cap_v: float, garage: dict[str, float]) -> list[Szenario]:
    sz = [Szenario("Bestand"), Szenario("+ Na-Speicher (ohne Garagen-PV)", cap_v, mit_victron=True)]
    for key, kwp in garage.items():
        # ohne Speicher: Garagen-PV über einfachen Netz-WR (kein Victron-Leerlauf)
        sz.append(Szenario(f"+ Garagen-PV {key} ohne Speicher", 0.0, kwp, key, mit_victron=False))
        sz.append(Szenario(f"+ Na-Speicher + Garagen-PV {key}", cap_v, kwp, key, mit_victron=True))
    return sz


def lauf(cfg=None) -> dict:
    """Alle Szenarien über alle PVGIS-Jahre. Rückgabe: Jahreskennzahlen + Monatsdeltas."""
    cfg = cfg or load_config()
    from .spannung import alle_varianten, empfehlung
    from .pv_garage import belegung
    from . import frostschutz
    v = empfehlung(alle_varianten(cfg), cfg["gewaehlter_wr"])
    garage = {k: belegung(cfg, k).kwp for k in cfg["varianten_garage"]}
    bx = frostschutz.box(cfg, v.packs, v.serie)
    heiz = frostschutz.heizenergie_stunde(cfg, bx)
    sz_list = szenarien(cfg, v.e_nutzbar_kwh, garage)
    jahres, monate = [], {}
    for jahr in cfg["simulation"]["jahre"]:
        df = eingangsdaten(cfg, jahr)
        basis = None
        for sz in sz_list:
            r = simuliere(cfg, df, sz, heiz)
            m = monatsbilanz(r)
            if basis is None:
                basis = m
            v_ent = r["v_ent_dc"].sum()
            jahres.append({
                "jahr": jahr, "szenario": sz.name,
                "last_kwh": r["last"].sum(), "bezug_kwh": r["bezug"].sum(), "einsp_kwh": r["einsp"].sum(),
                "autarkie": 1 - r["bezug"].sum() / r["last"].sum(),
                "victron_entladen_kwh": v_ent,
                "zyklen_victron": v_ent / sz.victron_kwh if sz.victron_kwh else 0.0,
                "sungrow_zyklen": r["sg_ent"].sum() / (cfg["bestand"]["sungrow_speicher_kwh"]),
                "garage_dc_kwh": r["garage_dc"].sum(), "abgeregelt_kwh": r["abgeregelt"].sum(),
                "ev_kwh": r["ev"].sum(), "ev_pv_kwh": r["ev_pv"].sum(),
            })
            d = pd.DataFrame({
                "weniger_bezug_kwh": basis["bezug"] - m["bezug"],
                "weniger_einsp_kwh": basis["einsp"] - m["einsp"],
                "victron_entladen_kwh": m["v_ent_dc"],
            })
            monate.setdefault(sz.name, []).append(d)
    jahr_df = pd.DataFrame(jahres)
    mon = {k: sum(v) / len(v) for k, v in monate.items()}
    return {"jahre": jahr_df, "monate": mon, "victron_kwh": v.e_nutzbar_kwh, "garage_kwp": garage,
            "heizung_kwh_a": float(heiz.sum() / anzahl_jahre(heiz.index))}


if __name__ == "__main__":
    r = lauf()
    print(r["jahre"].groupby("szenario", sort=False).mean(numeric_only=True).round(1).to_string())
    for k, m in r["monate"].items():
        print(k); print(m.round(0).T.to_string())
