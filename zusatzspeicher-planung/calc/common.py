"""Gemeinsame Helfer: Konfiguration und PVGIS-Daten laden."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "calc" / "config.yaml"
DATA = ROOT / "data"


def load_config(path: Path | str = CONFIG_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


@lru_cache(maxsize=None)
def load_pvgis(name: str) -> pd.DataFrame:
    """PVGIS seriescalc-CSV (1 kWp, stündlich) -> DataFrame mit Spalten p_kw, g_wm2, t2m.

    Zeitstempel sind UTC (PVGIS-Konvention, Minute :10). Index wird auf volle
    Stunde gerundet und nach Europe/Berlin konvertiert.
    """
    path = DATA / "pvgis" / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} fehlt – mit `python -m calc.pvgis_download` laden (siehe data/README.md)"
        )
    rows = [l.strip().split(",") for l in open(path, encoding="utf-8") if l[:2] == "20"]
    idx = pd.to_datetime([r[0] for r in rows], format="%Y%m%d:%H%M", utc=True).floor("h")
    df = pd.DataFrame(
        {
            "p_kw": np.array([float(r[1]) for r in rows]) / 1000.0,
            "g_wm2": [float(r[2]) for r in rows],
            "t2m": [float(r[4]) for r in rows],
        },
        index=idx.tz_convert("Europe/Berlin"),
    )
    return df


def anzahl_jahre(index) -> float:
    """Anzahl Jahre einer Stundenreihe (robust gegen die UTC->Lokalzeit-Verschiebung am Rand)."""
    return len(index) / 8766.0


def interp_table(table, x):
    """Lineare Interpolation in einer [[x, y], ...]-Tabelle."""
    xs = np.array([p[0] for p in table], dtype=float)
    ys = np.array([p[1] for p in table], dtype=float)
    return np.interp(x, xs, ys)
