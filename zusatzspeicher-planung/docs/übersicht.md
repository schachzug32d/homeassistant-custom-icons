# Übersicht

## Bestand (fix)

| Komponente | Daten |
|---|---|
| Haus | Bj. 1996, Leipzig-Gundorf, 3-phasig |
| Hybrid-WR | Sungrow SH10RT-V112 (10 kW) + SBR128 (12,8 kWh) |
| PV Hauptdach | 16 kWp Ost/West (≈ 80°/260°, 30–33°), Eging 400 W EG-M54-HLV |
| Netzmessung | Sungrow iHomeManager (Regelpunkt des Sungrow) |
| E-Auto | VW ID.4, ≈ 15.000 km/a, ≈ 2/3 zu Hause geladen (≈ 1.980 kWh/a an der Wallbox, Verbrauch angenommen) |
| Weitere | Wallbox Sungrow AC22E, Balkon-PV APsystems EZ1, Home Assistant (Sungrow per Modbus), n8n |

## Geplant (Planungsstand dieses Repos)

```mermaid
flowchart TB
  subgraph Bestand
    PVH[PV Hauptdach 16 kWp] --> SG[SH10RT + SBR128]
    SG <--> UV[(Hausnetz)]
    EZ1[Balkon EZ1] --> UV
    IHM[iHomeManager<br/>Netzpunkt] --- UV
  end
  subgraph Neu["Neu: eigenständiges 48-V-System in der Garage"]
    PVG[PV Garage ≈ 2,4 kWp<br/>O/W 10°] --> MPPT[SmartSolar MPPT 150/35]
    MPPT --> BAT[(Na-Ionen 2 × 16S<br/>20,2 kWh nenn / ≈ 18,9 nutzbar)]
    BAT <--> MP[MultiPlus-II 48/5000<br/>ESS Mode 3, ≤ 4,6 kVA, 1~]
    BMS[2 × JK Inverter-BMS] -. CAN .- GX[Cerbo GX]
    MP -. VE.Bus .- GX
  end
  MP <--> UV
  HA[Home Assistant] -- Modbus-TCP Sollwert --> GX
  HA -- Modbus lesen --> SG
```

## Arbeitspakete → Dateien

| # | Aufgabe | Rechnung | Dokument |
|---|---|---|---|
| 1 | Spannungsfenster 15–18S | `calc/spannung.py` | `ergebnisse.md` §1 |
| 2 | PV Garage: Belegung, Strings, Ertrag | `calc/pv_garage.py`, `data/pvgis/` | `ergebnisse.md` §2 |
| 3 | Energiebilanz stündlich | `calc/simulation.py`, `calc/lastprofil.py`, `calc/eauto.py` | `ergebnisse.md` §3 |
| 4 | Steuerung Sungrow ↔ Victron | – | `steuerung.md`, `ha/packages/` |
| 5 | Frostschutz | `calc/frostschutz.py` | `elektrik.md` §5, `ergebnisse.md` §5 |
| 6 | Elektrik/Schutz | `calc/elektrik.py` | `elektrik.md`, `ergebnisse.md` §6 |
| 7 | Stückliste | – | `../bom.csv` |
| 8 | Formales | – | `formales.md` |
| – | Annahmen / offene Fragen | `calc/config.yaml` | `annahmen.md`, `offene_fragen.md` |

## Modellgrenzen (bewusst)

- **Stundenauflösung:** Lastspitzen innerhalb einer Stunde werden geglättet. Eigenverbrauch und Autarkie werden
  dadurch eher überschätzt, im Bestand wie mit Zusatzspeicher gleichermaßen. Für die Differenzen ist das weniger
  kritisch.
- **PVGIS:** reale Wetterjahre 2019–2023, aber keine Nahverschattung, kein Schnee, keine Verschmutzung. Die flache
  Variante (0°) ist dadurch zu optimistisch.
- **Batterie:** Energiemodell mit konstanten Wirkungsgraden und festem SoC-Fenster aus der Spannungsanalyse.
  Keine Alterung, keine Temperaturabhängigkeit.
- **Lastprofil:** synthetischer Platzhalter. Die Ergebnisse zur Energiebilanz sind bis zum HA-Import **nur
  qualitativ** belastbar.
