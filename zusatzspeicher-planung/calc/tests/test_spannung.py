import pytest

from calc import spannung


def test_16s_victron_grenzen(cfg):
    v = spannung.analysiere(cfg, "victron_mp2_48_5000", 16)
    # unten: (38 + 2) / 16 = 2.5 V ; oben: Zelle 4.0 - 0.05 (64/16 = 4.0 wäre höher)
    assert v.u_zelle_unten == pytest.approx(2.5)
    assert v.u_zelle_oben == pytest.approx(3.95)
    assert v.packs == 2 and v.zellen == 32
    assert v.e_nenn_kwh == pytest.approx(20.16)


def test_mehr_serie_begrenzt_oben_durch_wr(cfg):
    v = spannung.analysiere(cfg, "victron_mp2_48_5000", 18)
    assert v.u_zelle_oben == pytest.approx(64 / 18, abs=1e-3)
    assert "WR-Ladespannung" in v.begrenzt_durch


def test_nutzbar_kleiner_nenn_und_monoton_in_fenster(cfg):
    for v in spannung.alle_varianten(cfg):
        assert 0 < v.e_nutzbar_kwh <= v.e_nenn_kwh * 1.05
        assert v.u_pack_oben <= cfg["wechselrichter"][v.wr]["u_lade_max_V"] + 1e-9
        assert v.u_pack_unten >= cfg["wechselrichter"][v.wr]["u_dc_min_V"]


def test_volle_zelle_energie_nahe_nenn(cfg):
    # Integral über 0..100 % sollte in der Nähe von U_nenn * Ah liegen (Plausibilität der OCV-Annahme)
    e = spannung.zell_energie_wh(cfg["zelle"], 0.0, 1.0)
    assert 0.9 * 630 < e < 1.1 * 630


def test_bms_grenze_filtert_empfehlung(cfg):
    emp = spannung.empfehlung(spannung.alle_varianten(cfg), "victron_mp2_48_5000")
    assert emp.serie <= cfg["bms"]["max_serie"]
    assert emp.serie == 16


def test_ocv_muss_monoton_sein(cfg):
    cfg["zelle"]["ocv_kurve"][3][1] = 1.0
    with pytest.raises(ValueError):
        spannung.analysiere(cfg, "victron_mp2_48_5000", 16)
