"""Aufgabe 2: Belegung Garagen-Flachdach + String-Auslegung + Ertrag (PVGIS).

Koordinaten: x = Ost-West-Richtung, y = Nord-Süd-Richtung (y=0 Südkante).
Belegbare Fläche = Innenmaß Attika - Randabstand je Seite - verschatteter Südstreifen.
Randabstand je Seite = max(randabstand_min, Attika-Schattenlänge bei Auslegungs-Sonnenhöhe),
wobei für die Schattenlänge nur der Teil der Attika zählt, der über die Modulunterkante ragt.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd

from .common import anzahl_jahre, load_config, load_pvgis


@dataclass
class Belegung:
    variante: str
    typ: str
    neigung: int
    ausrichtung: str          # hoch/quer bezogen auf die Neigungsrichtung
    module: int
    kwp: float
    feld_x_m: float
    feld_y_m: float
    raster: str
    flaeche_x_m: float
    flaeche_y_m: float
    rand_m: float
    hinweise: list = field(default_factory=list)


def belegbare_flaeche(cfg) -> tuple[float, float, float]:
    g = cfg["garage"]
    if g["laengsachse"].upper() == "NS":
        aussen_x, aussen_y = g["breite_m"], g["laenge_m"]
    else:
        aussen_x, aussen_y = g["laenge_m"], g["breite_m"]
    h_eff = max(0.0, g["attika_hoehe_m"] - g["modul_hoehe_ueber_dach_m"])
    schatten = h_eff / math.tan(math.radians(g["sonnenhoehe_auslegung_grad"]))
    rand = max(g["randabstand_min_m"], schatten)
    innen_x = aussen_x - 2 * g["attika_breite_m"]
    innen_y = aussen_y - 2 * g["attika_breite_m"]
    fx = innen_x - 2 * rand
    # Süden: verschatteter Streifen ersetzt den Randabstand, wenn größer
    fy = innen_y - rand - max(rand, g["verschattung_sued_m"])
    return max(fx, 0.0), max(fy, 0.0), rand


def _anzahl(laenge, mass, fuge):
    return max(0, int((laenge + fuge) // (mass + fuge)))


def belegung(cfg, key: str) -> Belegung:
    var = cfg["varianten_garage"][key]
    m, g = cfg["modul"], cfg["garage"]
    fx, fy, rand = belegbare_flaeche(cfg)
    fuge = g["luecke_modul_m"]
    best = None
    for ausr, (d_neig, d_quer) in {
        "quer": (m["breite_m"], m["laenge_m"]),   # kurze Seite in Neigungsrichtung
        "hoch": (m["laenge_m"], m["breite_m"]),
    }.items():
        if var["typ"] == "flach":
            # flach: Neigungsrichtung egal, beide Rasterrichtungen prüfen
            for a, b in ((d_neig, d_quer), (d_quer, d_neig)):
                nx, ny = _anzahl(fx, a, fuge), _anzahl(fy, b, fuge)
                cand = (nx * ny, ausr, nx, ny, f"{nx} x {ny} (flach)",
                        nx * (a + fuge) - fuge, ny * (b + fuge) - fuge)
                best = cand if best is None or cand[0] > best[0] else best
        else:
            # Ost/West-Zelt: Neigung in x-Richtung, First in N-S (y) Richtung
            proj = d_neig * math.cos(math.radians(var["neigung"]))
            zelt_b = 2 * proj + g["firstluecke_ow_m"]
            n_zelt = max(0, int((fx + g["wartungsgang_m"]) // (zelt_b + g["wartungsgang_m"])))
            ny = _anzahl(fy, d_quer, fuge)
            n = n_zelt * 2 * ny
            cand = (n, ausr, n_zelt, ny, f"{n_zelt} Doppelreihe(n) O/W x {ny} Module je Seite",
                    n_zelt * zelt_b + max(0, n_zelt - 1) * g["wartungsgang_m"],
                    ny * (d_quer + fuge) - fuge)
            # Rest-Streifen: einseitige Reihe (nur Ost oder West) prüfen
            rest = fx - cand[5] - (g["wartungsgang_m"] if n_zelt else 0)
            if rest >= proj:
                cand = (n + ny,) + cand[1:4] + (cand[4] + f" + 1 Einzelreihe x {ny}",
                        cand[5] + proj, cand[6])
            best = cand if best is None or cand[0] > best[0] else best
    n, ausr, _, _, raster, bx, by = best
    hinweise = []
    if var["typ"] == "flach" and var["neigung"] < 5:
        hinweise.append("Neigung < 5°: Selbstreinigung schlecht, Verschmutzung/Schneelast, Wasserstand am Rahmen")
    if g["dach_tragreserve_kg_m2"] is None:
        hinweise.append("Statik offen: Ballast + Module ca. 15–30 kg/m² prüfen lassen")
    return Belegung(key, var["typ"], var["neigung"], ausr, n, round(n * m["p_stc_W"] / 1000, 2),
                    round(bx, 2), round(by, 2), raster, round(fx, 2), round(fy, 2), round(rand, 2), hinweise)


# ----------------------------------------------------------------------------- Strings

@dataclass
class StringAuslegung:
    mppt: str
    serie: int
    parallel: int
    module: int
    voc_kalt_V: float
    vmp_warm_V: float
    vmp_kalt_V: float
    isc_A: float
    p_lade_max_W: float
    p_pv_W: float
    ok: bool
    grund: str


def string_optionen(cfg, n_module: int, u_bat_max: float) -> list[StringAuslegung]:
    m = cfg["modul"]
    dt_kalt = m["t_zelle_min_C"] - 25
    dt_warm = m["t_zelle_max_C"] - 25
    voc_k = m["voc_V"] * (1 + m["tk_voc_pct_K"] / 100 * dt_kalt)
    vmp_w = m["vmp_V"] * (1 + m["tk_vmp_pct_K"] / 100 * dt_warm)
    vmp_k = m["vmp_V"] * (1 + m["tk_vmp_pct_K"] / 100 * dt_kalt)
    res = []
    for mp in cfg["mppt_kandidaten"]:
        for s in range(1, n_module + 1):
            if n_module % s:
                continue
            p = n_module // s
            voc = s * voc_k
            vmpw = s * vmp_w
            isc = p * m["isc_A"]
            p_lade = mp["i_lade_A"] * u_bat_max
            grund = []
            if voc > mp["voc_max_V"]:
                grund.append(f"Voc kalt {voc:.0f} V > {mp['voc_max_V']} V")
            if vmpw < u_bat_max + cfg["mppt_spannungsabstand_V"]:
                grund.append(f"Vmp warm {vmpw:.0f} V < U_bat+{cfg['mppt_spannungsabstand_V']} V")
            if isc > mp["isc_max_A"]:
                grund.append(f"Isc {isc:.1f} A > {mp['isc_max_A']} A")
            if p > 2:
                grund.append("> 2 Strings parallel -> Stringsicherungen nötig")
            res.append(StringAuslegung(mp["name"], s, p, n_module, round(voc, 1), round(vmpw, 1),
                                       round(s * vmp_k, 1), round(isc, 1), round(p_lade),
                                       n_module * m["p_stc_W"], not grund, "; ".join(grund) or "ok"))
    return res


def beste_strings(optionen: list[StringAuslegung]) -> StringAuslegung | None:
    ok = [o for o in optionen if o.ok]
    if not ok:
        return None
    # kleinster Regler, der die PV-Leistung (Ladeleistung >= 0,9 * P_STC) aufnimmt
    passt = [o for o in ok if o.p_lade_max_W >= 0.9 * o.p_pv_W] or ok
    return min(passt, key=lambda o: (o.p_lade_max_W, o.parallel))


# ----------------------------------------------------------------------------- Ertrag

def ertrag_kwh_pro_kwp(cfg, key: str) -> pd.DataFrame:
    """Monatswerte kWh/kWp (Mittel der PVGIS-Jahre). O/W: Mittel aus Ost- und Westreihe."""
    reihen = [load_pvgis(n)["p_kw"] for n in cfg["varianten_garage"][key]["pvgis"]]
    p = sum(reihen) / len(reihen)
    jahre = anzahl_jahre(p.index)
    mon = p.groupby(p.index.month).sum() / jahre
    return mon.rename(key)


def profil_kw_pro_kwp(cfg, key: str) -> pd.Series:
    reihen = [load_pvgis(n)["p_kw"] for n in cfg["varianten_garage"][key]["pvgis"]]
    return sum(reihen) / len(reihen)


def bericht(cfg=None) -> dict:
    cfg = cfg or load_config()
    from .spannung import alle_varianten, empfehlung
    v = empfehlung(alle_varianten(cfg), cfg["gewaehlter_wr"])
    out = {}
    for key in cfg["varianten_garage"]:
        b = belegung(cfg, key)
        mon = ertrag_kwh_pro_kwp(cfg, key)
        opts = string_optionen(cfg, b.module, v.u_pack_oben) if b.module else []
        out[key] = {
            "belegung": b,
            "spez_ertrag": float(mon.sum()),
            "ertrag_kwh": float(mon.sum() * b.kwp),
            "monat_kwh": (mon * b.kwp).round(0),
            "strings": opts,
            "string_empfehlung": beste_strings(opts),
        }
    return out


if __name__ == "__main__":
    for k, r in bericht().items():
        b = r["belegung"]
        print(k, b.module, b.kwp, b.raster, round(r["ertrag_kwh"]), r["string_empfehlung"])
