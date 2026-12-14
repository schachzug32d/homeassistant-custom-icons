"""Alle Rechnungen ausführen und docs/ergebnisse.md erzeugen.   python -m calc.run_all"""
from __future__ import annotations

import copy
from datetime import date

import pandas as pd

from .common import ROOT, load_config
from . import elektrik, frostschutz, pv_garage, simulation, spannung

MON = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


def _md(df: pd.DataFrame, fmt="{:.0f}") -> str:
    cols = [str(c) for c in df.columns]
    s = "| | " + " | ".join(cols) + " |\n|---|" + "---|" * len(cols) + "\n"
    for idx, row in df.iterrows():
        s += f"| {idx} | " + " | ".join(fmt.format(v) if isinstance(v, (int, float)) else str(v) for v in row) + " |\n"
    return s


def wert_eur(cfg, d_bezug, d_einsp):
    w = cfg["wirtschaft"]
    return d_bezug * w["strompreis_eur_kwh"] - d_einsp * w["einspeiseverguetung_eur_kwh"]


def sensitivitaet(cfg) -> pd.DataFrame:
    """Jahresverbrauch/E-Auto variieren: Nutzen Speicher + Garagen-PV (ow10)."""
    ev = "ID.4 " + cfg["eauto"]["strategie"] if cfg["eauto"]["aktiv"] else "kein E-Auto"
    fälle = [(f"Haushalt 4.000 kWh + {ev}", 4000, 0), (f"Haushalt 5.000 kWh + {ev} (Default)", 5000, 0),
             (f"Haushalt 7.000 kWh + {ev}", 7000, 0)]
    zeilen = []
    for name, j, ev in fälle:
        c = copy.deepcopy(cfg)
        c["last"]["quelle"] = "platzhalter"
        c["last"]["jahresverbrauch_kwh"] = j
        c["last"]["ev_jahresverbrauch_kwh"] = ev
        c["simulation"]["jahre"] = cfg["simulation"]["jahre"]
        r = simulation.lauf(c)["jahre"].groupby("szenario", sort=False).mean(numeric_only=True)
        b = r.loc["Bestand"]
        sp = r.loc["+ Na-Speicher (ohne Garagen-PV)"]
        gs = r.loc["+ Na-Speicher + Garagen-PV ow10"]
        g = r.loc["+ Garagen-PV ow10 ohne Speicher"]
        zeilen.append({
            "Fall": name,
            "Bezug Bestand [kWh]": b.bezug_kwh,
            "Δ Bezug Speicher [kWh]": b.bezug_kwh - sp.bezug_kwh,
            "Δ Bezug Speicher+GaragePV [kWh]": b.bezug_kwh - gs.bezug_kwh,
            "Δ Bezug nur GaragePV [kWh]": b.bezug_kwh - g.bezug_kwh,
            "Zyklen/a Na": sp.zyklen_victron,
            "€/a Speicher": wert_eur(cfg, b.bezug_kwh - sp.bezug_kwh, b.einsp_kwh - sp.einsp_kwh),
            "€/a Speicher+GaragePV": wert_eur(cfg, b.bezug_kwh - gs.bezug_kwh, b.einsp_kwh - gs.einsp_kwh),
            "€/a nur GaragePV": wert_eur(cfg, b.bezug_kwh - g.bezug_kwh, b.einsp_kwh - g.einsp_kwh),
        })
    return pd.DataFrame(zeilen).set_index("Fall")


EV_FAELLE = [
    ("A: abends 11 kW, Speicher dürfen ins Auto", dict(strategie="abends", p_abends_kw=11.0, speicher_duerfen_auto_laden=True)),
    ("B: abends 4,1 kW, Speicher dürfen ins Auto", dict(strategie="abends", p_abends_kw=4.1, speicher_duerfen_auto_laden=True)),
    ("C: abends 11 kW, Speicher gesperrt", dict(strategie="abends", p_abends_kw=11.0, speicher_duerfen_auto_laden=False)),
    ("D: PV-Überschuss (werktags 7–17 weg)", dict(strategie="pv_ueberschuss", speicher_duerfen_auto_laden=True)),
    ("E: PV-Überschuss + 2 Homeoffice-Tage", dict(strategie="pv_ueberschuss", speicher_duerfen_auto_laden=True,
                                                  homeoffice_tage=[0, 4])),
]
EV_SZ = ["Bestand", "+ Na-Speicher (ohne Garagen-PV)", "+ Garagen-PV ow10 ohne Speicher",
         "+ Na-Speicher + Garagen-PV ow10"]


def eauto_vergleich(cfg) -> pd.DataFrame:
    zeilen = []
    for name, par in EV_FAELLE:
        c = copy.deepcopy(cfg)
        c["eauto"].update(par, aktiv=True)
        r = simulation.lauf(c)["jahre"].groupby("szenario", sort=False).mean(numeric_only=True)
        b = r.loc["Bestand"]
        for sz in EV_SZ:
            x = r.loc[sz]
            zeilen.append({
                "Ladestrategie": name, "Szenario": sz,
                "Auto [kWh]": x.ev_kwh, "davon PV-Überschuss [kWh]": x.ev_pv_kwh,
                "Netzbezug [kWh]": x.bezug_kwh, "Autarkie [%]": x.autarkie * 100,
                "Δ Bezug [kWh]": b.bezug_kwh - x.bezug_kwh,
                "€/a ggü. Bestand": wert_eur(cfg, b.bezug_kwh - x.bezug_kwh, b.einsp_kwh - x.einsp_kwh),
                "Zyklen Na/a": x.zyklen_victron,
            })
    return pd.DataFrame(zeilen)


def main():
    cfg = load_config()
    out = [f"# Rechenergebnisse (automatisch erzeugt)\n\nErzeugt mit `python -m calc.run_all` am {date.today()}. "
           "**Nicht von Hand bearbeiten.** Alle Eingaben: `calc/config.yaml`, Status der Werte: "
           "`docs/annahmen.md`. Lastprofil: **"
           + ("PLATZHALTER (synthetisch)" if cfg["last"]["quelle"] == "platzhalter" else "HA-Import")
           + f"**, {cfg['last']['jahresverbrauch_kwh']} kWh/a.\n"]

    # 1 Spannung
    vs = spannung.alle_varianten(cfg)
    emp = spannung.empfehlung(vs, cfg["gewaehlter_wr"])
    out.append("\n## 1. Spannungsfenster\n\nZellgrenzen 1,5–4,0 V und OCV-Kurve sind **Annahmen**. "
               "Reserve für Spannungseinbruch unter Last ist auf die WR-Minimalspannung aufgeschlagen.\n\n")
    out.append(spannung.als_markdown(vs))
    out.append(f"\n**Empfehlung ({cfg['gewaehlter_wr']}): {emp.serie}S × {emp.packs} Packs = {emp.zellen} Zellen**, "
               f"Pack {emp.u_pack_unten:.1f}–{emp.u_pack_oben:.1f} V "
               f"(Zelle {emp.u_zelle_unten:.2f}–{emp.u_zelle_oben:.2f} V), "
               f"nominal {emp.e_nenn_kwh:.1f} kWh, nutzbar ≈ {emp.e_nutzbar_kwh:.1f} kWh.\n")

    # 2 PV
    pv = pv_garage.bericht(cfg)
    fx, fy, rand = pv_garage.belegbare_flaeche(cfg)
    out.append(f"\n## 2. PV Garagendach\n\nBelegbare Fläche (Ost-West × Nord-Süd): {fx:.2f} m × {fy:.2f} m "
               f"(Randabstand {rand:.2f} m je Seite, Süd-Verschattung {cfg['garage']['verschattung_sued_m']} m, "
               f"Längsachse {cfg['garage']['laengsachse']} – **offen**).\n\n"
               "| Variante | Module | kWp | Raster | Feld [m] | spez. Ertrag [kWh/kWp·a] | Ertrag [kWh/a] | String-Empfehlung |\n"
               "|---|---|---|---|---|---|---|---|\n")
    for k, r in pv.items():
        b, s = r["belegung"], r["string_empfehlung"]
        st = (f"{s.mppt}: {s.serie}S{s.parallel}P, Voc(-15 °C) {s.voc_kalt_V} V, Vmp(70 °C) {s.vmp_warm_V} V, "
              f"Isc {s.isc_A} A" if s else "–")
        out.append(f"| {k} ({b.neigung}°) | {b.module} | {b.kwp} | {b.raster} ({b.ausrichtung}) | "
                   f"{b.feld_x_m}×{b.feld_y_m} | {r['spez_ertrag']:.0f} | {r['ertrag_kwh']:.0f} | {st} |\n")
    out.append("\nSpez. Ertrag aus PVGIS 5.3/SARAH3, Mittel 2019–2023, 14 % Systemverluste, O/W = Mittel beider "
               "Seiten. Attika-/Nahverschattung ist in PVGIS **nicht** enthalten (nur über Randabstand berücksichtigt).\n\n"
               "Monatserträge [kWh]:\n\n")
    out.append(_md(pd.DataFrame({k: r["monat_kwh"].values for k, r in pv.items()}, index=MON).T))
    k0 = next(iter(pv))
    out.append("\nAlle zulässigen String-Optionen (Variante " + k0 + "):\n\n| MPPT | S×P | Voc kalt | Vmp warm | Isc | P_Lade max | ok |\n|---|---|---|---|---|---|---|\n")
    for o in pv[k0]["strings"]:
        out.append(f"| {o.mppt} | {o.serie}×{o.parallel} | {o.voc_kalt_V} | {o.vmp_warm_V} | {o.isc_A} | {o.p_lade_max_W} | {o.grund} |\n")

    # 3 Simulation
    res = simulation.lauf(cfg)
    j = res["jahre"].groupby("szenario", sort=False).mean(numeric_only=True)
    j = j[["last_kwh", "bezug_kwh", "einsp_kwh", "autarkie", "victron_entladen_kwh", "zyklen_victron",
           "sungrow_zyklen", "garage_dc_kwh"]]
    b = j.loc["Bestand"]
    j["Δ Bezug"] = b.bezug_kwh - j.bezug_kwh
    j["€/a"] = [wert_eur(cfg, b.bezug_kwh - r.bezug_kwh, b.einsp_kwh - r.einsp_kwh) for _, r in j.iterrows()]
    j["autarkie"] = (j["autarkie"] * 100).round(1)
    out.append(f"\n## 3. Energiebilanz (Mittel {cfg['simulation']['jahre'][0]}–{cfg['simulation']['jahre'][-1]})\n\n"
               f"Na-Speicher nutzbar {res['victron_kwh']:.1f} kWh; Last enthält bei Victron-Szenarien Leerlauf "
               f"({cfg['wechselrichter'][cfg['gewaehlter_wr']]['leerlauf_W']} W) und Boxheizung "
               f"({res['heizung_kwh_a']:.0f} kWh/a). €/a = ΔBezug·Strompreis − ΔEinspeisung·Vergütung "
               "(Preise **offen**).\n\n")
    out.append(_md(j))
    for name in ["+ Na-Speicher (ohne Garagen-PV)", "+ Na-Speicher + Garagen-PV ow10"]:
        m = res["monate"][name].copy()
        m.index = MON
        out.append(f"\nMonatswirkung „{name}“ gegenüber Bestand [kWh]:\n\n")
        out.append(_md(m.T))
    out.append("\n### Entlade-Priorität: Victron zuerst vs. Sungrow zuerst\n\n"
               "| Priorität | Szenario | Bezug [kWh] | Einspeisung [kWh] | Zyklen Na/a | Zyklen Sungrow/a |\n|---|---|---|---|---|---|\n")
    for prio in ("victron", "sungrow"):
        c = copy.deepcopy(cfg)
        c["simulation"]["prioritaet_entladen"] = prio
        rr = simulation.lauf(c)["jahre"].groupby("szenario", sort=False).mean(numeric_only=True)
        for name in ("+ Na-Speicher (ohne Garagen-PV)", "+ Na-Speicher + Garagen-PV ow10"):
            x = rr.loc[name]
            out.append(f"| {prio} zuerst | {name} | {x.bezug_kwh:.0f} | {x.einsp_kwh:.0f} | "
                       f"{x.zyklen_victron:.0f} | {x.sungrow_zyklen:.0f} |\n")
    e = cfg["eauto"]
    from .eauto import jahresbedarf_kwh
    out.append(f"\n### E-Auto {e['modell']}: Ladestrategien\n\n"
               f"{e['fahrleistung_km_a']} km/a, davon {e['anteil_zuhause']:.0%} zu Hause geladen, "
               f"{e['verbrauch_kwh_100km']} kWh/100 km (**Annahme**) + {e['ladeverluste']:.0%} Ladeverluste "
               f"→ **{jahresbedarf_kwh(e):.0f} kWh/a an der Wallbox** (Winter +{e['saison_amplitude']:.0%}, "
               f"Sommer −{e['saison_amplitude']:.0%}). Auto werktags {e['abwesend_werktags'][0]}–"
               f"{e['abwesend_werktags'][1]} Uhr weg (**offen**). Bestand = jeweils gleiche Ladestrategie ohne Zusatzsystem.\n\n")
    ev_df = eauto_vergleich(cfg)
    cols = list(ev_df.columns)
    out.append("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n")
    for _, row in ev_df.iterrows():
        out.append("| " + " | ".join(f"{v:.0f}" if isinstance(v, float) else str(v) for v in row) + " |\n")
    out.append("\n### Sensitivität Haushaltsverbrauch (Platzhalterprofil skaliert)\n\n")
    out.append(_md(sensitivitaet(cfg)))

    # 5 Frost
    fr = frostschutz.bericht(cfg, emp.packs, emp.serie)
    out.append("\n## 5. Frostschutz Batteriebox\n\n"
               f"Zellmaße/-masse **Annahme**. Auslegung T_außen {cfg['frost']['t_aussen_auslegung_C']} °C, "
               f"T_soll {cfg['frost']['t_soll_C']} °C. Jahresenergie mit PVGIS-T2m + {cfg['frost']['garage_offset_K']} K "
               "Garagen-Offset (24-h-Mittel).\n\n| Dämmung [mm] | Box außen [m] | UA [W/K] | Verlust Auslegung [W] | "
               "Heizung empf. [W] | Heizenergie [kWh/a] | Auskühlen 15→5 °C bei −10 °C [h] |\n|---|---|---|---|---|---|---|\n")
    for d, r in fr.items():
        bx = r["box"]
        out.append(f"| {d*1000:.0f} | {'×'.join(f'{x:.2f}' for x in bx.aussen_m)} | {bx.ua_W_K} | {bx.q_auslegung_W} | "
                   f"{bx.p_heizung_empf_W:.0f} | {r['heiz_kwh_a']} | {r['auskuehl_15_auf_5_bei_-10']} |\n")

    # 6 Elektrik
    out.append("\n## 6. DC-Vorbemessung (Elektrofachkraft prüft)\n\n| Kreis | I_Betrieb [A] | Sicherung [A] | "
               "Querschnitt [mm²] | Länge einf. [m] | ΔU [V] | ΔU [%] | bei U [V] | Hinweis |\n|---|---|---|---|---|---|---|---|---|\n")
    for k in elektrik.kreise(cfg):
        out.append(f"| {k.name} | {k.i_betrieb_A} | {k.sicherung_A or '–'} | {k.querschnitt_mm2} | {k.laenge_m} | "
                   f"{k.du_V} | {k.du_pct} | {k.u_bezug_V} | {k.hinweis} |\n")
    out.append(f"\nProspektiver Kurzschlussstrom Sammelschiene (Ri-Annahme {cfg['zelle']['innenwiderstand_mOhm']} mΩ/Zelle): "
               f"≈ {elektrik.kurzschlussstrom_kA(cfg, emp.serie, emp.packs)} kA → Sicherungen mit DC-Ausschaltvermögen "
               "deutlich darüber (Class-T ≥ 20 kA o. ä.).\n")

    (ROOT / "docs" / "ergebnisse.md").write_text("".join(out), encoding="utf-8")
    print("docs/ergebnisse.md geschrieben")


if __name__ == "__main__":
    main()
