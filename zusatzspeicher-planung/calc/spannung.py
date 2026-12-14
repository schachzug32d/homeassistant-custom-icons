"""Aufgabe 1: Spannungsfenster-Analyse nS gegen Wechselrichter-Fenster.

Nutzbare Kapazität wird über die (angenommene) Ruhespannungskurve bestimmt:
  Zellgrenzen  u_oben  = min(u_max - abstand_oben, U_lade_max_WR / n)
               u_unten = max(u_min + abstand_unten, (U_dc_min_WR + reserve) / n)
  SoC-Fenster  = OCV^-1(u_oben) - OCV^-1(u_unten)
  Energie      = Ah * ∫ OCV(SoC) dSoC über das Fenster
Vereinfachung: Ruhespannung, kein Lastabfall (dafür die Reserve), keine Temperatur.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .common import load_config


@dataclass
class Variante:
    wr: str
    serie: int
    packs: int
    zellen: int
    u_zelle_oben: float
    u_zelle_unten: float
    u_pack_oben: float
    u_pack_unten: float
    soc_unten: float
    soc_oben: float
    e_nenn_kwh: float
    e_nutzbar_kwh: float
    nutzungsgrad: float
    bms_ok: bool
    ziel_ok: bool
    begrenzt_durch: str


def _ocv_arrays(zelle):
    soc = np.array([p[0] for p in zelle["ocv_kurve"]], dtype=float) / 100.0
    u = np.array([p[1] for p in zelle["ocv_kurve"]], dtype=float)
    if np.any(np.diff(u) <= 0):
        raise ValueError("OCV-Kurve muss streng monoton steigen")
    return soc, u


def soc_aus_spannung(zelle, u):
    soc, uu = _ocv_arrays(zelle)
    return float(np.interp(u, uu, soc))


def zell_energie_wh(zelle, soc_a, soc_b, n=2000):
    """Energie einer Zelle zwischen zwei SoC-Werten (Wh), Integration der OCV."""
    soc, uu = _ocv_arrays(zelle)
    x = np.linspace(soc_a, soc_b, n)
    return float(np.trapezoid(np.interp(x, soc, uu), x) * zelle["kapazitaet_Ah"])


def analysiere(cfg: dict, wr_key: str, serie: int) -> Variante:
    z = cfg["zelle"]
    wr = cfg["wechselrichter"][wr_key]
    sp = cfg["speicher"]

    oben_zelle = z["u_max_V"] - z["sicherheitsabstand_oben_V"]
    oben_wr = wr["u_lade_max_V"] / serie
    unten_zelle = z["u_min_V"] + z["sicherheitsabstand_unten_V"]
    unten_wr = (wr["u_dc_min_V"] + wr["reserve_einbruch_V"]) / serie
    u_oben = min(oben_zelle, oben_wr)
    u_unten = max(unten_zelle, unten_wr)
    grenzen = []
    grenzen.append("oben: WR-Ladespannung" if oben_wr < oben_zelle else "oben: Zelle")
    grenzen.append("unten: WR-Minimalspannung" if unten_wr > unten_zelle else "unten: Zelle")

    soc_u, soc_o = soc_aus_spannung(z, u_unten), soc_aus_spannung(z, u_oben)
    e_zelle_nenn = z["nennspannung_V"] * z["kapazitaet_Ah"] / 1000.0
    e_zelle_nutz = zell_energie_wh(z, soc_u, soc_o) / 1000.0

    e_pack_nenn = serie * e_zelle_nenn
    packs = max(1, math.ceil(sp["ziel_kwh_min"] / e_pack_nenn - 1e-9))
    e_nenn = packs * e_pack_nenn
    return Variante(
        wr=wr_key,
        serie=serie,
        packs=packs,
        zellen=packs * serie,
        u_zelle_oben=round(u_oben, 3),
        u_zelle_unten=round(u_unten, 3),
        u_pack_oben=round(u_oben * serie, 2),
        u_pack_unten=round(u_unten * serie, 2),
        soc_unten=round(soc_u, 3),
        soc_oben=round(soc_o, 3),
        e_nenn_kwh=round(e_nenn, 2),
        e_nutzbar_kwh=round(packs * serie * e_zelle_nutz, 2),
        nutzungsgrad=round(e_zelle_nutz / e_zelle_nenn, 3),
        bms_ok=serie <= cfg["bms"]["max_serie"],
        ziel_ok=sp["ziel_kwh_min"] <= e_nenn <= sp["ziel_kwh_max"] + 1e-9,
        begrenzt_durch=", ".join(grenzen),
    )


def alle_varianten(cfg: dict | None = None) -> list[Variante]:
    cfg = cfg or load_config()
    out = []
    for wr_key in cfg["wechselrichter"]:
        for n in cfg["speicher"]["serien_varianten"]:
            out.append(analysiere(cfg, wr_key, n))
    return out


def empfehlung(varianten: list[Variante], wr_key: str) -> Variante:
    """Beste Variante: BMS-kompatibel, Zielgröße erfüllt, max. nutzbare Energie je Zelle."""
    kand = [v for v in varianten if v.wr == wr_key and v.bms_ok and v.ziel_ok]
    if not kand:
        kand = [v for v in varianten if v.wr == wr_key]
    return max(kand, key=lambda v: (v.nutzungsgrad, -v.zellen))


def als_markdown(varianten: list[Variante]) -> str:
    kopf = (
        "| WR | Serie | Packs | Zellen | U_Zelle min–max [V] | U_Pack min–max [V] | SoC-Fenster | "
        "E_nenn [kWh] | E_nutzbar [kWh] | Nutzungsgrad | BMS ok | Ziel 20–25 | begrenzt durch |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    )
    zeilen = [
        f"| {v.wr} | {v.serie}S | {v.packs} | {v.zellen} | {v.u_zelle_unten:.2f}–{v.u_zelle_oben:.2f} | "
        f"{v.u_pack_unten:.1f}–{v.u_pack_oben:.1f} | {v.soc_unten:.0%}–{v.soc_oben:.0%} | "
        f"{v.e_nenn_kwh:.1f} | {v.e_nutzbar_kwh:.1f} | {v.nutzungsgrad:.0%} | "
        f"{'ja' if v.bms_ok else 'nein'} | {'ja' if v.ziel_ok else 'nein'} | {v.begrenzt_durch} |"
        for v in varianten
    ]
    return kopf + "\n".join(zeilen) + "\n"


if __name__ == "__main__":
    vs = alle_varianten()
    print(als_markdown(vs))
