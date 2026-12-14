import pytest

from calc import elektrik, frostschutz


def test_mehr_daemmung_weniger_verlust(cfg):
    q = []
    for d in (0.04, 0.08, 0.12):
        cfg["frost"]["daemmung_dicke_m"] = d
        q.append(frostschutz.box(cfg, 2, 16).q_auslegung_W)
    assert q[0] > q[1] > q[2]


def test_ua_formel(cfg):
    bx = frostschutz.box(cfg, 2, 16)
    f = cfg["frost"]
    assert bx.ua_W_K == pytest.approx(f["waermebruecken_zuschlag"] * f["daemmung_lambda_W_mK"]
                                      / f["daemmung_dicke_m"] * bx.flaeche_m2, rel=1e-2)


def test_auskuehlzeit(cfg):
    bx = frostschutz.box(cfg, 2, 16)
    assert frostschutz.auskuehlzeit_h(bx, 15, 5, 10) == float("inf")
    assert 0 < frostschutz.auskuehlzeit_h(bx, 15, 5, -10) < 100


def test_dc_strom_bei_minimalspannung(cfg):
    k = elektrik.kreise(cfg)[0]
    assert k.i_betrieb_A == pytest.approx(4000 / 0.94 / 40.0, abs=0.1)
    assert k.sicherung_A >= k.i_betrieb_A
    assert cfg["elektrik"]["belastbarkeit_A"][k.querschnitt_mm2] >= k.sicherung_A
    assert k.du_pct <= cfg["elektrik"]["du_max_dc_pct"]


def test_pack_abgang_traegt_vollen_strom(cfg):
    ks = elektrik.kreise(cfg)
    assert ks[1].i_betrieb_A >= ks[0].i_betrieb_A
