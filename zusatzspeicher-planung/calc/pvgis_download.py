"""PVGIS-Stundenreihen (normiert auf 1 kWp) herunterladen.

Quelle: EU JRC PVGIS 5.3, Datenbank SARAH3. Aufruf:  python -m calc.pvgis_download
PVGIS-Azimut: 0 = Süd, -90 = Ost, +90 = West. Kompass 80° -> -100, 260° -> +80.
"""
from __future__ import annotations

import urllib.request

from .common import DATA, load_config

BASE = "https://re.jrc.ec.europa.eu/api/v5_3/seriescalc"

REIHEN = {
    # name: (neigung, pvgis_azimut)
    "hauptdach_ost": (31, -100),
    "hauptdach_west": (31, 80),
    "garage_flach": (0, 0),
    "garage_ow10_ost": (10, -100),
    "garage_ow10_west": (10, 80),
    "garage_ow15_ost": (15, -100),
    "garage_ow15_west": (15, 80),
    "garage_sued15": (15, 0),
}


def main(start: int = 2019, end: int = 2023) -> None:
    cfg = load_config()
    lat, lon = cfg["standort"]["lat"], cfg["standort"]["lon"]
    out = DATA / "pvgis"
    out.mkdir(parents=True, exist_ok=True)
    for name, (angle, aspect) in REIHEN.items():
        url = (
            f"{BASE}?lat={lat}&lon={lon}&startyear={start}&endyear={end}"
            f"&pvcalculation=1&peakpower=1&loss=14&angle={angle}&aspect={aspect}"
            "&outputformat=csv&browser=0"
        )
        with urllib.request.urlopen(url, timeout=120) as r:
            (out / f"{name}.csv").write_bytes(r.read())
        print("ok", name)


if __name__ == "__main__":
    main()
