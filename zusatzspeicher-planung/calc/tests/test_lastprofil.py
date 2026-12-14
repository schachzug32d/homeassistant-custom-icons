import pandas as pd
import pytest

from calc import lastprofil


def test_platzhalter_summe():
    idx = pd.date_range("2021-01-01", "2021-12-31 23:00", freq="h", tz="Europe/Berlin")
    s = lastprofil.platzhalter(idx, 5000)
    assert s.sum() == pytest.approx(5000 * len(idx) / 8766, rel=1e-6)
    assert s[idx.month == 1].mean() > s[idx.month == 7].mean()


def test_ha_csv_leistung(tmp_path):
    p = tmp_path / "h.csv"
    p.write_text("entity_id,state,last_changed\n"
                 "sensor.x,1000,2024-01-01T00:00:00Z\n"
                 "sensor.x,unavailable,2024-01-01T00:20:00Z\n"
                 "sensor.x,2000,2024-01-01T00:30:00Z\n"
                 "sensor.x,500,2024-01-01T01:00:00Z\n"
                 "sensor.x,700,2024-01-01T01:30:00Z\n")
    s = lastprofil.load_ha_csv(p, "sensor.x")
    assert s.iloc[0] == pytest.approx(1.5, abs=0.02)   # 30 min 1 kW + 30 min 2 kW


def test_ha_csv_zaehler(tmp_path):
    p = tmp_path / "e.csv"
    p.write_text("entity_id,state,last_changed\n"
                 "sensor.e,100.0,2024-01-01T00:00:00Z\n"
                 "sensor.e,100.5,2024-01-01T00:59:00Z\n"
                 "sensor.e,101.5,2024-01-01T01:59:00Z\n"
                 "sensor.e,102.0,2024-01-01T02:59:00Z\n")
    s = lastprofil.load_ha_csv(p)
    assert list(s.round(3)) == [1.0, 0.5]
