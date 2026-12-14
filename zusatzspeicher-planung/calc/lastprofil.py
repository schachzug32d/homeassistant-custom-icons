"""Lastprofil: Platzhalter-Generator und Import aus Home Assistant.

PLATZHALTER: Das synthetische Profil ist KEINE Messung und kein Standardlastprofil,
sondern nur eine plausible Tagesform (Grundlast + Morgen-/Abendspitze, Winter höher),
skaliert auf `last.jahresverbrauch_kwh`. Für belastbare Ergebnisse HA-Daten importieren.

HA-Import (`load_ha_csv`): CSV aus dem HA-Verlauf ("Daten herunterladen") mit Spalten
    entity_id,state,last_changed
  - Leistungssensor (W oder kW): zeitgewichteter Stundenmittelwert
  - Energiezähler (kWh, total_increasing): Stundendifferenz (Zählerresets werden ignoriert)
Ergebnis: stündliche Serie in kW (= kWh/h), Index Europe/Berlin.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# relative Tagesform (Stunde 0..23), dimensionslos
_TAG = np.array([
    0.55, 0.50, 0.48, 0.47, 0.48, 0.55, 0.80, 1.10, 1.05, 0.95, 0.95, 1.05,
    1.20, 1.10, 0.95, 0.90, 0.95, 1.15, 1.45, 1.60, 1.50, 1.30, 1.00, 0.72,
])


def platzhalter(index: pd.DatetimeIndex, jahresverbrauch_kwh: float,
                ev_kwh: float = 0.0, ev_stunden=(18, 19, 20, 21)) -> pd.Series:
    h = index.hour.to_numpy()
    doy = index.dayofyear.to_numpy()
    saison = 1.0 + 0.18 * np.cos(2 * np.pi * (doy - 15) / 365.25)   # Jan +18 %, Jul -18 %
    wochenende = np.where(index.dayofweek.to_numpy() >= 5, 1.08, 1.0)
    roh = _TAG[h] * saison * wochenende
    jahre = len(index) / 8766.0
    last = roh / roh.sum() * jahresverbrauch_kwh * jahre
    if ev_kwh:
        ev = np.isin(h, list(ev_stunden)).astype(float)
        last = last + ev / ev.sum() * ev_kwh * jahre
    return pd.Series(last, index=index, name="last_kw")


def load_ha_csv(path: Path | str, entity_id: str | None = None) -> pd.Series:
    df = pd.read_csv(path)
    if entity_id:
        df = df[df["entity_id"] == entity_id]
    df = df[pd.to_numeric(df["state"], errors="coerce").notna()].copy()
    df["state"] = df["state"].astype(float)
    df["t"] = pd.to_datetime(df["last_changed"], utc=True, format="mixed")
    s = df.set_index("t")["state"].sort_index()
    if s.empty:
        raise ValueError("keine numerischen Werte in der CSV")
    monoton = (s.diff().dropna() >= -1e-9).mean() > 0.95
    if monoton:   # Energiezähler kWh
        stunde = s.resample("1h").last().ffill()
        d = stunde.diff().clip(lower=0)
        out = d.iloc[1:]
    else:         # Leistung -> zeitgewichtet
        if s.abs().median() > 50:   # vermutlich W
            s = s / 1000.0
        voll = s.resample("1min").ffill()
        out = voll.resample("1h").mean().dropna()
    out.index = out.index.tz_convert("Europe/Berlin")
    return out.rename("last_kw")


def auf_jahr_abbilden(last: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """Gemessenes Profil (beliebiger Zeitraum) auf das Simulationsjahr legen:
    Zuordnung über (Monat, Wochentag-Typ, Stunde)-Mittelwerte; Lücken -> Monats/Stundenmittel."""
    key = lambda ix: (ix.month, (ix.dayofweek >= 5).astype(int), ix.hour)
    m, w, h = key(last.index)
    tab = last.groupby([m, w, h]).mean()
    tab2 = last.groupby(last.index.hour).mean()
    mi, wi, hi = key(index)
    vals = [tab.get((a, b, c), tab2.get(c, np.nan)) for a, b, c in zip(mi, wi, hi)]
    return pd.Series(vals, index=index, name="last_kw").fillna(last.mean())
