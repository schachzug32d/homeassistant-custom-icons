"""E-Auto-Lademodell (VW ID.4 an der AC22E).

Ladebedarf (kWh an der Wallbox) entsteht täglich um 0 Uhr:
    E_Jahr = km/a * Anteil_zuhause * Verbrauch/100 * (1 + Ladeverluste)
mit saisonaler Gewichtung (Winter mehr). Das Auto ist nur zu Hause, wenn die Maske `zuhause` wahr ist.

Strategien (eauto.strategie):
  abends          Ab `abend_start` bis zur Abfahrt mit `p_abends_kw` laden, bis der Bedarf gedeckt ist.
                  Diese Last ist fest; sie wird aus PV/Speicher/Netz gedeckt wie die Hauslast.
  pv_ueberschuss  Laden nur, wenn der PV-Überschuss (nach Hauslast, VOR den Hausspeichern) >= p_min ist.
                  Übersteigt der offene Bedarf `puffer_max_kwh`, wird abends mit p_min nachgeladen,
                  bis der Bedarf auf die Hälfte des Puffers gesunken ist (Hysterese).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def jahresbedarf_kwh(e: dict) -> float:
    return e["fahrleistung_km_a"] * e["anteil_zuhause"] * e["verbrauch_kwh_100km"] / 100 * (1 + e["ladeverluste"])


def tagesbedarf(e: dict, index: pd.DatetimeIndex) -> np.ndarray:
    """kWh, die jeweils in der ersten Stunde eines Tages als Bedarf hinzukommen (sonst 0)."""
    neu_tag = np.r_[True, index.date[1:] != index.date[:-1]]
    doy = index.dayofyear.to_numpy()
    w = np.where(neu_tag, 1 + e["saison_amplitude"] * np.cos(2 * np.pi * (doy - 15) / 365.25), 0.0)
    tage = neu_tag.sum()
    return w / w.sum() * jahresbedarf_kwh(e) * tage / 365.25


def zuhause(e: dict, index: pd.DatetimeIndex) -> np.ndarray:
    h = index.hour.to_numpy()
    wd = index.dayofweek.to_numpy()
    a, b = e["abwesend_werktags"]
    weg = (wd < 5) & (h >= a) & (h < b) & ~np.isin(wd, e.get("homeoffice_tage", []))
    return ~weg


def ladefenster_abends(e: dict, index: pd.DatetimeIndex) -> np.ndarray:
    """Abend/Nacht: ab abend_start bis Abfahrtsstunde (werktags) bzw. 7 Uhr."""
    h = index.hour.to_numpy()
    return (h >= e["abend_start"]) | (h < e["abwesend_werktags"][0])
