"""Aufgabe 5: Frostschutz – Wärmebedarf einer gedämmten Batteriebox.

Modell: stationärer Transmissionsverlust Q = f_WB * (λ/d) * A_außen * (T_soll - T_garage).
A_außen aus Zellblock-Maßen (+ Innenrand, + Dämmstärke). Garagentemperatur =
gleitendes Mittel der Außentemperatur (PVGIS T2m) + Offset (Annahme).
Zusätzlich: Auskühlzeit der Zellmasse ohne Heizung (Zeitkonstante τ = m·c / (U·A)).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import pandas as pd

from .common import anzahl_jahre, load_config, load_pvgis


@dataclass
class Box:
    innen_m: tuple
    aussen_m: tuple
    flaeche_m2: float
    ua_W_K: float
    q_auslegung_W: float
    p_heizung_empf_W: float
    tau_h: float
    masse_zellen_kg: float


def box(cfg: dict, packs: int, serie: int) -> Box:
    z, f = cfg["zelle"], cfg["frost"]
    b, t, h = (x / 1000 for x in z["mass_mm"])
    # Anordnung: je Pack eine Reihe (Zellen hintereinander), Packs nebeneinander
    lx = serie * t + 0.04                     # + Endplatten/Verspannung (Annahme 2x2 cm)
    ly = packs * b + (packs - 1) * 0.03
    lz = h + f["hoehe_zusatz_m"]
    r = f["rand_innen_m"]
    innen = (lx + 2 * r, ly + 2 * r, lz + r)
    d = f["daemmung_dicke_m"]
    aussen = tuple(x + 2 * d for x in innen)
    # mittlere Fläche (innen/außen) als Bezug
    def fl(a):
        return 2 * (a[0] * a[1] + a[0] * a[2] + a[1] * a[2])
    a = (fl(innen) + fl(aussen)) / 2
    ua = f["waermebruecken_zuschlag"] * f["daemmung_lambda_W_mK"] / d * a
    dt = f["t_soll_C"] - f["t_aussen_auslegung_C"]   # Garage wird bei Auslegung ≈ außen gesetzt
    q = ua * dt
    m = packs * serie * z["masse_kg"]
    tau = m * f["zellen_cp_J_kgK"] / ua / 3600
    return Box(tuple(round(x, 2) for x in innen), tuple(round(x, 2) for x in aussen), round(a, 2),
               round(ua, 3), round(q, 1), round(q * f["sicherheitsfaktor_heizung"], -1), round(tau, 1), m)


def garagentemperatur(cfg: dict) -> pd.Series:
    t = load_pvgis(cfg["bestand"]["pvgis_ost"])["t2m"]
    f = cfg["frost"]
    return t.rolling(f["garage_mittelung_h"], min_periods=1).mean() + f["garage_offset_K"]


def heizenergie_stunde(cfg: dict, bx: Box) -> pd.Series:
    """kWh je Stunde Heizenergie (Thermostat hält t_soll; Eigenwärme der Zellen vernachlässigt)."""
    tg = garagentemperatur(cfg)
    q = (cfg["frost"]["t_soll_C"] - tg).clip(lower=0) * bx.ua_W_K / 1000.0
    return q.rename("heizung_kw")


def auskuehlzeit_h(bx: Box, t_start: float, t_ziel: float, t_umg: float) -> float:
    """Zeit bis Zellblock ohne Heizung von t_start auf t_ziel fällt (Newton-Abkühlung)."""
    if t_ziel <= t_umg:
        return math.inf
    return bx.tau_h * math.log((t_start - t_umg) / (t_ziel - t_umg))


def bericht(cfg=None, packs=2, serie=16) -> dict:
    cfg = cfg or load_config()
    out = {}
    for d in (0.04, 0.06, 0.08, 0.10, 0.12):
        c = {**cfg, "frost": {**cfg["frost"], "daemmung_dicke_m": d}}
        bx = box(c, packs, serie)
        e = heizenergie_stunde(c, bx)
        jahre = anzahl_jahre(e.index)
        out[d] = {"box": bx, "heiz_kwh_a": round(float(e.sum() / jahre), 1),
                  "heiz_monat": (e.groupby(e.index.month).sum() / jahre).round(1),
                  "auskuehl_15_auf_5_bei_-10": round(auskuehlzeit_h(bx, 15, 5, -10), 1)}
    return out


if __name__ == "__main__":
    for d, r in bericht().items():
        print(d, r["box"].q_auslegung_W, r["box"].p_heizung_empf_W, r["heiz_kwh_a"], r["auskuehl_15_auf_5_bei_-10"])
