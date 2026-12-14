import pytest

from calc import pv_garage


def test_flaeche_und_rand(cfg):
    fx, fy, rand = pv_garage.belegbare_flaeche(cfg)
    # Attika 0.2 m hoch, Modul 0.1 m über Dach -> 0.1 / tan(15°) = 0.373 m > 0.3 m
    assert rand == pytest.approx(0.1 / 0.2679, abs=0.01)
    assert fx == pytest.approx(4.0 - 0.4 - 2 * rand, abs=1e-6)
    assert fy == pytest.approx(7.0 - 0.4 - rand - 1.0, abs=1e-6)


def test_module_passen_auf_flaeche(cfg):
    for k in cfg["varianten_garage"]:
        b = pv_garage.belegung(cfg, k)
        assert b.feld_x_m <= b.flaeche_x_m + 1e-6
        assert b.feld_y_m <= b.flaeche_y_m + 1e-6
        assert b.module >= 1


def test_ohne_verschattung_nicht_weniger(cfg):
    n1 = pv_garage.belegung(cfg, "flach").module
    cfg["garage"]["verschattung_sued_m"] = 0
    assert pv_garage.belegung(cfg, "flach").module >= n1


def test_voc_kalt(cfg):
    opts = pv_garage.string_optionen(cfg, 6, 63.2)
    o = next(o for o in opts if o.serie == 3)
    assert o.voc_kalt_V == pytest.approx(3 * 37.3 * (1 + 0.0027 * 40), abs=0.1)


def test_string_regeln(cfg):
    opts = pv_garage.string_optionen(cfg, 6, 63.2)
    for o in opts:
        mp = next(m for m in cfg["mppt_kandidaten"] if m["name"] == o.mppt)
        if o.ok:
            assert o.voc_kalt_V <= mp["voc_max_V"]
            assert o.vmp_warm_V >= 63.2 + cfg["mppt_spannungsabstand_V"]
    best = pv_garage.beste_strings(opts)
    assert best is not None and best.ok


def test_pvgis_ertrag_plausibel(cfg):
    spez = pv_garage.ertrag_kwh_pro_kwp(cfg, "ow10").sum()
    assert 750 < spez < 1100
