"""Aufgabe 6: DC-Ströme, Sicherungen, Querschnitte (Vorbemessung – Elektrofachkraft prüft!).

Bemessungsstrom Batterie-Kreis bei MINIMALER Batteriespannung:
    I = P_AC_dauer / (eta_WR * U_min)
Jeder Pack-Abgang wird auf den VOLLEN Strom ausgelegt (ein Pack muss allein tragen können,
wenn das BMS des anderen abschaltet). Querschnitt: Belastbarkeit >= Sicherung UND ΔU <= Ziel.
"""
from __future__ import annotations

from dataclasses import dataclass

from .common import load_config


@dataclass
class Kreis:
    name: str
    i_betrieb_A: float
    sicherung_A: int
    querschnitt_mm2: int
    laenge_m: float
    du_V: float
    du_pct: float
    u_bezug_V: float
    hinweis: str


def naechste(reihe, wert):
    for r in sorted(reihe):
        if r >= wert:
            return r
    raise ValueError(f"kein Wert >= {wert}")


def querschnitt(cfg, i_sich, i_betrieb, laenge, u, du_max_pct):
    e = cfg["elektrik"]
    for q in sorted(e["belastbarkeit_A"]):
        if e["belastbarkeit_A"][q] < i_sich:
            continue
        du = i_betrieb * 2 * laenge * e["rho_cu_Ohm_mm2_m"] / q
        if du / u * 100 <= du_max_pct:
            return q, du
    raise ValueError("kein Querschnitt in Tabelle ausreichend")


def kreise(cfg=None, u_min=None, u_max=None, strings=None) -> list[Kreis]:
    cfg = cfg or load_config()
    from .spannung import alle_varianten, empfehlung
    v = empfehlung(alle_varianten(cfg), cfg["gewaehlter_wr"])
    u_min = u_min or v.u_pack_unten
    u_max = u_max or v.u_pack_oben
    wr = cfg["wechselrichter"][cfg["gewaehlter_wr"]]
    e = cfg["elektrik"]
    out = []
    i_wr = wr["p_ac_dauer_W"] / wr["eta_wr"] / u_min
    i_lad = wr.get("lader_A", 0)
    i_b = max(i_wr, i_lad)
    s = naechste(e["sicherungs_reihe_A"], i_b * 1.15)
    q, du = querschnitt(cfg, s, i_b, e["kabel_laenge_bat_wr_m"], u_min, e["du_max_dc_pct"])
    out.append(Kreis("Sammelschiene -> MultiPlus-II", round(i_b, 1), s, q, e["kabel_laenge_bat_wr_m"],
                     round(du, 2), round(du / u_min * 100, 2), u_min,
                     f"Spitze {wr['p_ac_spitze_W']} W -> {wr['p_ac_spitze_W']/wr['eta_wr']/u_min:.0f} A kurzzeitig; "
                     "Victron-Handbuch-Empfehlung (Sicherung/Querschnitt) hat Vorrang"))
    # Pack-Abgänge: voller Strom je Pack (WR + MPPT-Ladestrom gleichzeitig möglich)
    from .pv_garage import bericht as pvb
    pv = pvb(cfg)
    i_mppt = max((r["string_empfehlung"].p_lade_max_W / u_max for r in pv.values() if r["string_empfehlung"]), default=0)
    i_pack = max(i_wr, i_lad + i_mppt)
    sp = naechste(e["sicherungs_reihe_A"], i_pack * 1.15)
    qp, dup = querschnitt(cfg, sp, i_pack, 1.5, u_min, e["du_max_dc_pct"])
    out.append(Kreis("je Pack (BMS) -> Sammelschiene", round(i_pack, 1), sp, qp, 1.5, round(dup, 2),
                     round(dup / u_min * 100, 2), u_min,
                     "Sicherung direkt am Pack-Pluspol, hohes Ausschaltvermögen (Class-T/NH-DC), "
                     "JK-BMS 200 A Dauer prüfen"))
    if i_mppt:
        i_m = i_mppt
        sm = naechste(e["sicherungs_reihe_A"], i_m * 1.25)
        qm, dum = querschnitt(cfg, sm, i_m, e["kabel_laenge_mppt_bat_m"], u_min, e["du_max_dc_pct"])
        out.append(Kreis("MPPT -> Sammelschiene", round(i_m, 1), sm, qm, e["kabel_laenge_mppt_bat_m"],
                         round(dum, 2), round(dum / u_min * 100, 2), u_min,
                         "Sicherung batterieseitig"))
        # PV-String
        rec = next(r["string_empfehlung"] for r in pv.values() if r["string_empfehlung"])
        i_str = cfg["modul"]["isc_A"] * 1.25
        q_pv = None
        for qq in (4, 6, 10):
            du_pv = cfg["modul"]["imp_A"] * 2 * e["kabel_laenge_pv_m"] * e["rho_cu_Ohm_mm2_m"] / qq
            if du_pv / rec.vmp_warm_V * 100 <= e["du_max_pv_pct"] and e["belastbarkeit_A"].get(qq, 0) >= i_str:
                q_pv = qq; break
        out.append(Kreis(f"PV-String ({rec.serie} in Reihe) -> MPPT", cfg["modul"]["imp_A"], 0, q_pv or 10,
                         e["kabel_laenge_pv_m"], round(du_pv, 2), round(du_pv / rec.vmp_warm_V * 100, 2),
                         rec.vmp_warm_V,
                         f"Solarkabel; {rec.parallel} Strings parallel -> keine Stringsicherung nötig (<= 2); "
                         f"DC-Trennschalter >= {rec.voc_kalt_V:.0f} V DC"))
    return out


def kurzschlussstrom_kA(cfg=None, serie=16, packs=2, r_extern_mOhm=1.0) -> float:
    """Grobe Abschätzung prospektiver Kurzschlussstrom an der Sammelschiene (Annahme Ri!)."""
    cfg = cfg or load_config()
    z = cfg["zelle"]
    r_pack = serie * z["innenwiderstand_mOhm"] + r_extern_mOhm
    return round(packs * serie * z["nennspannung_V"] / r_pack, 1)


if __name__ == "__main__":
    for k in kreise():
        print(k)
    print("Ik ~", kurzschlussstrom_kA(), "kA")
