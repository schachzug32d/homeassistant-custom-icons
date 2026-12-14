# Elektrik, Schutz, Frostschutz

> **Vorbemessung zur Planung, keine Ausführungsplanung.** Arbeiten am Hausanschluss, am Zählerschrank, an der
> AC-Verteilung und die Inbetriebnahme gegenüber dem Netzbetreiber gehören ausschließlich in die Hände eines
> **im Installateurverzeichnis des Netzbetreibers eingetragenen Elektroinstallateurs** (NAV §13). Die Zahlen
> stammen aus `calc/elektrik.py` (Ergebnisse siehe `ergebnisse.md` §6).

## 1. Einpoliges Übersichtsschaltbild

```mermaid
flowchart LR
  subgraph NETZ["Hausanschluss / Zählerschrank (EFK)"]
    HAK[HAK] --> Z[Zweirichtungszähler / iMSys]
    Z --> IHM[Sungrow iHomeManager<br/>Netzpunkt-Messung]
    IHM --> UV[Unterverteilung Haus]
  end
  UV -->|"3~ LS + RCD (bestehend)"| SG[Sungrow SH10RT<br/>+ SBR128]
  SG --- PVH[PV Hauptdach 16 kWp]
  UV -->|"1~ L? LS 25 A + RCD 30 mA Typ A/B*"| MP[Victron MultiPlus-II 48/5000<br/>AC-in, ≤ 4,6 kVA]
  UV -->|1~ andere Phase| EZ1[APsystems EZ1 Balkon]
  UV --> WB[Wallbox AC22E]
  MP -->|"VE.Bus"| GX[Cerbo GX<br/>Modbus-TCP / Node-RED]
  GX ---|LAN| HA[Home Assistant]
  HA ---|Modbus-TCP| SG
  subgraph GARAGE["Garage: gedämmte Batteriebox (Zellen + BMS), Technik außerhalb der Box"]
    MP ==>|"DC 35 mm², 125 A"| BUS[DC-Sammelschiene<br/>+ Hauptschalter]
    BUS ==>|"125 A Class-T"| P1[Pack 1: 16S Na<br/>JK Inverter-BMS]
    BUS ==>|"125 A Class-T"| P2[Pack 2: 16S Na<br/>JK Inverter-BMS]
    MPPT[SmartSolar MPPT 150/35] ==>|"10 mm², 50 A"| BUS
    P1 ---|CAN| GX
  end
  PVG[PV Garage 6 × 400 W<br/>3S2P] -->|"PV 6 mm², DC-Trenner, SPD Typ 2 DC"| MPPT
```
\*RCD-Typ laut Victron-Handbuch und EFK (MultiPlus-II mit Trafo → Herstellerangabe prüfen).

ASCII-Variante (DC-Seite):

```
 PV Garage 3S2P ─[DC-Trenner ≥150 V]─[SPD DC]─ MPPT 150/35 ─[F 50 A]─┐
                                                                    │  DC-Sammelschiene 48 V
 Pack 1 (16S, JK-BMS) ─[F1 125 A Class-T]─[Q1 Batterieschalter]─────┤
 Pack 2 (16S, JK-BMS) ─[F2 125 A Class-T]─[Q2 Batterieschalter]─────┤
                                                                    └─[F3 125 A]─[Vorladung]─ MultiPlus-II DC
 MultiPlus-II AC-in ─[RCD 30 mA]─[LS B/C 25 A]─ Unterverteilung (Phase ≠ EZ1)   ← EFK
```

## 2. DC-Seite (Ergebnisse der Rechnung, Default-Parameter)

| Kreis | Bemessungsstrom | Sicherung | Querschnitt | Begründung |
|---|---|---|---|---|
| Sammelschiene → MultiPlus-II | 4000 W / 0,94 / **40 V** = 106 A | 125 A | 35 mm² (≤ 3 m) | Strom bei **minimaler** Batteriespannung. Kurzzeitige Spitzen bis ca. 240 A (9 kW) dürfen nicht auslösen |
| je Pack → Sammelschiene | 106 A (**voller Strom je Pack**) | 125 A Class-T am Pack | 35 mm² | Schaltet ein BMS ab, muss der andere Pack allein tragen |
| MPPT → Sammelschiene | 35 A | 50 A | 10 mm² | |
| PV-String → MPPT | Imp 12,9 A, Isc×1,25 = 17 A | keine (≤ 2 Strings) | 6 mm² Solarkabel (15 m) | ΔU 1,45 % |

Weitere Punkte:
- **Kurzschlussstrom:** Prismatische Zellen liefern mehrere kA (Abschätzung ≈ 10 kA bei angenommenem Ri). Deshalb
  Sicherungen mit DC-Ausschaltvermögen ≥ 20 kA (Class-T oder NH mit DC-Bemessung), jeweils **direkt am Pluspol**.
  Keine KFZ-ANL/MEGA als Pack-Sicherung.
- **Vorladung:** Der MultiPlus-II hat große Eingangskondensatoren. Vor dem Zuschalten über einen Widerstand vorladen
  (Vorlade-Taster am Batterieschalter, oder die Vorladefunktion des BMS falls vorhanden → offen).
- **Trennstellen:** je Pack ein Batterieschalter (DC-bemessen, ≥ 125 A), PV-DC-Lasttrennschalter ≥ 150 V DC am
  MPPT, AC-Trennung über LS/RCD in der UV.
- **Verschienung** zwischen den Zellen: Kupfer-Busbars passend zum Zellterminal. Anzugsmoment laut Zelldatenblatt
  (offen). Zellen **verspannen** (Endplatten, Gewindestangen), falls der Hersteller das vorschreibt.
- **Querschnitt:** Victron-Handbuch für MP-II 48/5000 (in Erinnerung: 35 mm² bis 5 m, 125 A) hat Vorrang. Die
  Belastbarkeitstabelle in `config.yaml` ist eine konservative Annahme. Die EFK prüft nach DIN VDE 0298-4
  (Häufung, Umgebungstemperatur).

## 3. Überspannungs- und Anlagenschutz

| Schutz | Vorschlag | Wer |
|---|---|---|
| AC-SPD Typ 1+2 / Typ 2 in der UV/am Zählerschrank | prüfen, ob vorhanden (Haus 1996 → wahrscheinlich nicht). Nach VDE 0100-443/-534 bei Änderungen/Erweiterungen gefordert | **EFK** |
| DC-SPD Typ 2 PV-seitig am MPPT | bei Leitungslänge > 10 m oder wenn die Garage ein eigenes Gebäude ist | EFK / DIY nach Absprache |
| Potentialausgleich Gestell + Batteriebox | Montagegestell PV und Batteriebox-Metall in den Schutzpotentialausgleich (≥ 6 mm² Cu bzw. 16 mm² bei Blitzschutz) | **EFK** |
| Garage = separates Gebäude? | dann eigener Erder/Potentialausgleich, SPD an beiden Leitungsenden, Zuleitung neu dimensionieren | **EFK**, offen |
| RCD | 30 mA. Typ laut Herstellerangabe des MP-II | **EFK** |
| NA-Schutz | integriert im MultiPlus-II (4105-Zertifikat). Gesamtleistung 10 + 4,6 + 0,8 kVA < 30 kVA → kein zentraler NA-Schutz nötig | **EFK** / Netzbetreiber |
| Brandschutz Box | nicht brennbare Box (Stahlblech) mit Dämmung außen oder nicht brennbarer Dämmung innen (Mineralwolle statt XPS bei Kontakt zu Stromschienen). Rauchmelder in der Garage (vernetzt mit HA). Abstand zu brennbarem Lagergut | DIY |

## 4. Was macht die Elektrofachkraft, was geht in Eigenleistung?

| Eigenleistung (mit Sachkunde, Abnahme durch EFK) | **Nur Elektrofachkraft** |
|---|---|
| Zellen prüfen, Top-Balancing, Pack-Montage, BMS-Verdrahtung | Anschluss an die Hausinstallation / UV / Zählerschrank |
| Batteriebox, Dämmung, Heizung (Schutzkleinspannung oder steckerfertig) | Leitungsschutz, RCD, SPD, Potentialausgleich |
| DC-Verkabelung Batterie ↔ MP-II ↔ MPPT (vorbereiten) | Prüfung nach DIN VDE 0100-600 + Prüfprotokoll |
| PV-Montage auf der Garage, Stringverkabelung (bis Trennschalter) | Anmeldung beim Netzbetreiber, Inbetriebnahmeprotokoll (4105) |
| Victron/HA-Konfiguration | NA-Schutz-Einstellungen bestätigen, Messkonzept |

## 5. Frostschutz Batteriebox

Rechnung siehe `calc/frostschutz.py` und `ergebnisse.md` §5. Annahmen: 2 Packs à 16 Zellen in Reihe hintereinander,
Zellmaß 174 × 72 × 207 mm (**offen**), 10 cm Rand, λ = 0,035 W/mK, Zuschlag 30 % für Wärmebrücken.

| Dämmung | Verlust bei −16 °C außen / +5 °C Box | empf. Heizleistung (×2) | Heizenergie/Jahr |
|---|---|---|---|
| 60 mm | ≈ 64 W | 130 W | ≈ 8 kWh |
| **80 mm (Vorschlag)** | ≈ 51 W | **100 W** | ≈ 6 kWh |
| 100 mm | ≈ 43 W | 90 W | ≈ 5 kWh |

- Die Heizenergie ist vernachlässigbar (der Victron-Leerlauf braucht ≈ 175 kWh/a). Dämmung lohnt sich vor allem
  wegen der **Trägheit**: Bei 80 mm dauert es ohne Heizung ≈ 8 h, bis die Box bei −10 °C außen von 15 °C auf 5 °C
  abkühlt.
- **Ob überhaupt geheizt werden muss, hängt allein am Lade-Temperaturbereich der Zelle (offen).** Na-Ionen-Zellen
  werden oft mit Laden bis −10 °C oder darunter beworben. Steht das im Datenblatt, reicht Dämmung plus Ladesperre
  im BMS.
- Steuerung in 3 Ebenen:
  1. BMS: Ladesperre unter T_min (CCL = 0 → DVCC).
  2. Hardware-Thermostat in der Box: EIN < 5 °C / AUS > 10 °C, plus Übertemperaturbegrenzer 40 °C in Reihe.
  3. HA: Überwachung und Alarm, optional Shelly vor dem Thermostat (`ha/packages/zs_frostschutz.yaml`).

  Ob das JK-BMS selbst einen Heizausgang schalten kann, ist offen.
- Heizmatten (Silikon, 2 × 50 W) **unter** den Zellen, nicht seitlich an einzelnen Zellen, damit die Temperatur
  gleichmäßig bleibt. Temperaturfühler des BMS an der kältesten Stelle (Außenzelle).
- Wechselrichter und MPPT **außerhalb** der Box: Abwärme, Wartung, Brandlast.
