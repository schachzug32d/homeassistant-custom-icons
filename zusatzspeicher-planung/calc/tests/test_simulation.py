import numpy as np
import pandas as pd
import pytest

from calc import simulation
from calc.simulation import Szenario


def _df(cfg, n=48, pv=0.0, last=1.0, g=0.0):
    idx = pd.date_range("2021-06-01", periods=n, freq="h", tz="Europe/Berlin")
    df = pd.DataFrame({"pv_haupt": pv, "pv_balkon": 0.0, "last": last}, index=idx)
    for k in cfg["varianten_garage"]:
        df["g_" + k] = g
    return df


def test_energieerhaltung_bestand(cfg):
    df = simulation.eingangsdaten(cfg, 2021)
    r = simulation.simuliere(cfg, df, Szenario("Bestand"))
    # PV + Bezug = Last + Einspeisung + Speicherverluste + ΔSoC
    lhs = r["pv_ac"].sum() + r["bezug"].sum()
    rhs = r["last"].sum() + r["einsp"].sum() + (r["sg_lad"].sum() - r["sg_ent"].sum())
    assert lhs == pytest.approx(rhs, rel=1e-9)


def test_kein_netzladen(cfg):
    df = _df(cfg, pv=0.0, last=0.5)
    r = simulation.simuliere(cfg, df, Szenario("x", victron_kwh=10, mit_victron=True))
    assert r["v_lad_ac"].sum() == 0 and r["v_lad_dc"].sum() == 0


def test_victron_entlaedt_vor_sungrow(cfg):
    df = _df(cfg, n=3, pv=0.0, last=1.0)
    r = simulation.simuliere(cfg, df, Szenario("x", victron_kwh=10, mit_victron=True))
    assert r["sg_ent"].iloc[0] == 0 and r["v_ent_dc"].iloc[0] > 0


def test_sungrow_laedt_vor_victron(cfg):
    df = _df(cfg, n=1, pv=3.0, last=0.5)
    r = simulation.simuliere(cfg, df, Szenario("x", victron_kwh=10, mit_victron=True))
    assert r["sg_lad"].iloc[0] == pytest.approx(2.5 - cfg["wechselrichter"]["victron_mp2_48_5000"]["leerlauf_W"] / 1000)
    assert r["v_lad_ac"].iloc[0] == 0


def test_soc_grenzen(cfg):
    df = _df(cfg, n=200, pv=8.0, last=0.3)
    r = simulation.simuliere(cfg, df, Szenario("x", victron_kwh=5, mit_victron=True, garage_kwp=2, garage_variante="ow10"))
    assert r["soc_v"].max() <= 5 + 1e-9 and r["soc_v"].min() >= -1e-9
    cap_sg = cfg["bestand"]["sungrow_speicher_kwh"] * (cfg["bestand"]["sungrow_soc_max"] - cfg["bestand"]["sungrow_soc_min"])
    assert r["soc_sg"].max() <= cap_sg + 1e-9


def test_wr_leistungsgrenze(cfg):
    df = _df(cfg, n=5, pv=0.0, last=9.0)
    r = simulation.simuliere(cfg, df, Szenario("x", victron_kwh=20, mit_victron=True))
    p = min(cfg["wechselrichter"]["victron_mp2_48_5000"]["p_ac_dauer_W"], 4600) / 1000
    assert (r["v_ent_dc"] * cfg["wechselrichter"]["victron_mp2_48_5000"]["eta_wr"] <= p + 1e-9).all()


def test_speicher_reduziert_bezug_ohne_leerlauf(cfg):
    cfg["simulation"]["leerlauf_einrechnen"] = False
    df = simulation.eingangsdaten(cfg, 2021)
    b = simulation.simuliere(cfg, df, Szenario("B"))
    s = simulation.simuliere(cfg, df, Szenario("S", victron_kwh=18, mit_victron=True))
    assert s["bezug"].sum() <= b["bezug"].sum() + 1e-6
