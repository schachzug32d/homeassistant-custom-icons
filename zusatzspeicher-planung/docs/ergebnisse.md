# Rechenergebnisse (automatisch erzeugt)

Erzeugt mit `python -m calc.run_all` am 2026-12-14. **Nicht von Hand bearbeiten.** Alle Eingaben: `calc/config.yaml`, Status der Werte: `docs/annahmen.md`. Lastprofil: **PLATZHALTER (synthetisch)**, 5000 kWh/a.

## 1. Spannungsfenster

Zellgrenzen 1,5–4,0 V und OCV-Kurve sind **Annahmen**. Reserve für Spannungseinbruch unter Last ist auf die WR-Minimalspannung aufgeschlagen.

| WR | Serie | Packs | Zellen | U_Zelle min–max [V] | U_Pack min–max [V] | SoC-Fenster | E_nenn [kWh] | E_nutzbar [kWh] | Nutzungsgrad | BMS ok | Ziel 20–25 | begrenzt durch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| victron_mp2_48_5000 | 15S | 3 | 45 | 2.67–3.95 | 40.0–59.2 | 17%–99% | 28.4 | 25.0 | 88% | ja | nein | oben: Zelle, unten: WR-Minimalspannung |
| victron_mp2_48_5000 | 16S | 2 | 32 | 2.50–3.95 | 40.0–63.2 | 10%–99% | 20.2 | 18.9 | 94% | ja | ja | oben: Zelle, unten: WR-Minimalspannung |
| victron_mp2_48_5000 | 17S | 2 | 34 | 2.35–3.77 | 40.0–64.0 | 6%–93% | 21.4 | 19.1 | 89% | nein | ja | oben: WR-Ladespannung, unten: WR-Minimalspannung |
| victron_mp2_48_5000 | 18S | 2 | 36 | 2.22–3.56 | 40.0–64.0 | 4%–83% | 22.7 | 17.9 | 79% | nein | ja | oben: WR-Ladespannung, unten: WR-Minimalspannung |
| deye_lv_3ph | 15S | 3 | 45 | 2.77–3.95 | 41.5–59.2 | 21%–99% | 28.4 | 23.9 | 84% | ja | nein | oben: Zelle, unten: WR-Minimalspannung |
| deye_lv_3ph | 16S | 2 | 32 | 2.59–3.75 | 41.5–60.0 | 14%–92% | 20.2 | 16.6 | 82% | ja | ja | oben: WR-Ladespannung, unten: WR-Minimalspannung |
| deye_lv_3ph | 17S | 2 | 34 | 2.44–3.53 | 41.5–60.0 | 8%–82% | 21.4 | 15.8 | 74% | nein | ja | oben: WR-Ladespannung, unten: WR-Minimalspannung |
| deye_lv_3ph | 18S | 2 | 36 | 2.31–3.33 | 41.5–60.0 | 5%–69% | 22.7 | 14.1 | 62% | nein | ja | oben: WR-Ladespannung, unten: WR-Minimalspannung |

**Empfehlung (victron_mp2_48_5000): 16S × 2 Packs = 32 Zellen**, Pack 40.0–63.2 V (Zelle 2.50–3.95 V), nominal 20.2 kWh, nutzbar ≈ 18.9 kWh.

## 2. PV Garagendach

Belegbare Fläche (Ost-West × Nord-Süd): 2.85 m × 5.23 m (Randabstand 0.37 m je Seite, Süd-Verschattung 1.0 m, Längsachse NS – **offen**).

| Variante | Module | kWp | Raster | Feld [m] | spez. Ertrag [kWh/kWp·a] | Ertrag [kWh/a] | String-Empfehlung |
|---|---|---|---|---|---|---|---|
| flach (0°) | 6 | 2.4 | 2 x 3 (flach) (quer) | 2.29×5.21 | 909 | 2182 | SmartSolar MPPT 150/35: 3S2P, Voc(-15 °C) 124.0 V, Vmp(70 °C) 78.9 V, Isc 27.4 A |
| ow10 (10°) | 6 | 2.4 | 1 Doppelreihe(n) O/W x 3 Module je Seite (quer) | 2.28×5.21 | 902 | 2165 | SmartSolar MPPT 150/35: 3S2P, Voc(-15 °C) 124.0 V, Vmp(70 °C) 78.9 V, Isc 27.4 A |
| ow15 (15°) | 6 | 2.4 | 1 Doppelreihe(n) O/W x 3 Module je Seite (quer) | 2.24×5.21 | 895 | 2149 | SmartSolar MPPT 150/35: 3S2P, Voc(-15 °C) 124.0 V, Vmp(70 °C) 78.9 V, Isc 27.4 A |

Spez. Ertrag aus PVGIS 5.3/SARAH3, Mittel 2019–2023, 14 % Systemverluste, O/W = Mittel beider Seiten. Attika-/Nahverschattung ist in PVGIS **nicht** enthalten (nur über Randabstand berücksichtigt).

Monatserträge [kWh]:

| | Jan | Feb | Mär | Apr | Mai | Jun | Jul | Aug | Sep | Okt | Nov | Dez |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| flach | 39 | 81 | 170 | 260 | 318 | 343 | 312 | 265 | 200 | 108 | 54 | 32 |
| ow10 | 39 | 81 | 169 | 258 | 315 | 339 | 309 | 262 | 199 | 108 | 54 | 33 |
| ow15 | 39 | 81 | 168 | 256 | 312 | 335 | 306 | 260 | 197 | 108 | 54 | 33 |

Alle zulässigen String-Optionen (Variante flach):

| MPPT | S×P | Voc kalt | Vmp warm | Isc | P_Lade max | ok |
|---|---|---|---|---|---|---|
| SmartSolar MPPT 100/50 | 1×6 | 41.3 | 26.3 | 82.2 | 3160 | Vmp warm 26 V < U_bat+5 V; Isc 82.2 A > 60 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 100/50 | 2×3 | 82.7 | 52.6 | 41.1 | 3160 | Vmp warm 53 V < U_bat+5 V; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 100/50 | 3×2 | 124.0 | 78.9 | 27.4 | 3160 | Voc kalt 124 V > 100 V |
| SmartSolar MPPT 100/50 | 6×1 | 248.0 | 157.7 | 13.7 | 3160 | Voc kalt 248 V > 100 V |
| SmartSolar MPPT 150/35 | 1×6 | 41.3 | 26.3 | 82.2 | 2212 | Vmp warm 26 V < U_bat+5 V; Isc 82.2 A > 40 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 150/35 | 2×3 | 82.7 | 52.6 | 41.1 | 2212 | Vmp warm 53 V < U_bat+5 V; Isc 41.1 A > 40 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 150/35 | 3×2 | 124.0 | 78.9 | 27.4 | 2212 | ok |
| SmartSolar MPPT 150/35 | 6×1 | 248.0 | 157.7 | 13.7 | 2212 | Voc kalt 248 V > 150 V |
| SmartSolar MPPT 150/45 | 1×6 | 41.3 | 26.3 | 82.2 | 2844 | Vmp warm 26 V < U_bat+5 V; Isc 82.2 A > 50 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 150/45 | 2×3 | 82.7 | 52.6 | 41.1 | 2844 | Vmp warm 53 V < U_bat+5 V; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 150/45 | 3×2 | 124.0 | 78.9 | 27.4 | 2844 | ok |
| SmartSolar MPPT 150/45 | 6×1 | 248.0 | 157.7 | 13.7 | 2844 | Voc kalt 248 V > 150 V |
| SmartSolar MPPT 150/60 | 1×6 | 41.3 | 26.3 | 82.2 | 3792 | Vmp warm 26 V < U_bat+5 V; Isc 82.2 A > 50 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 150/60 | 2×3 | 82.7 | 52.6 | 41.1 | 3792 | Vmp warm 53 V < U_bat+5 V; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 150/60 | 3×2 | 124.0 | 78.9 | 27.4 | 3792 | ok |
| SmartSolar MPPT 150/60 | 6×1 | 248.0 | 157.7 | 13.7 | 3792 | Voc kalt 248 V > 150 V |
| SmartSolar MPPT 250/60 | 1×6 | 41.3 | 26.3 | 82.2 | 3792 | Vmp warm 26 V < U_bat+5 V; Isc 82.2 A > 35 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 250/60 | 2×3 | 82.7 | 52.6 | 41.1 | 3792 | Vmp warm 53 V < U_bat+5 V; Isc 41.1 A > 35 A; > 2 Strings parallel -> Stringsicherungen nötig |
| SmartSolar MPPT 250/60 | 3×2 | 124.0 | 78.9 | 27.4 | 3792 | ok |
| SmartSolar MPPT 250/60 | 6×1 | 248.0 | 157.7 | 13.7 | 3792 | ok |

## 3. Energiebilanz (Mittel 2019–2023)

Na-Speicher nutzbar 18.9 kWh; Last enthält bei Victron-Szenarien Leerlauf (20 W) und Boxheizung (6 kWh/a). €/a = ΔBezug·Strompreis − ΔEinspeisung·Vergütung (Preise **offen**).

| | last_kwh | bezug_kwh | einsp_kwh | autarkie | victron_entladen_kwh | zyklen_victron | sungrow_zyklen | garage_dc_kwh | Δ Bezug | €/a |
|---|---|---|---|---|---|---|---|---|---|---|
| Bestand | 6980 | 1669 | 9023 | 76 | 0 | 0 | 233 | 0 | 0 | 0 |
| + Na-Speicher (ohne Garagen-PV) | 7162 | 1406 | 8327 | 80 | 2450 | 129 | 82 | 0 | 263 | 29 |
| + Garagen-PV flach ohne Speicher | 6980 | 1651 | 11186 | 76 | 0 | 0 | 232 | 2321 | 19 | 179 |
| + Na-Speicher + Garagen-PV flach | 7162 | 1232 | 10379 | 83 | 2711 | 143 | 75 | 2321 | 437 | 248 |
| + Garagen-PV ow10 ohne Speicher | 6980 | 1650 | 11169 | 76 | 0 | 0 | 232 | 2303 | 19 | 178 |
| + Na-Speicher + Garagen-PV ow10 | 7162 | 1232 | 10361 | 83 | 2711 | 143 | 75 | 2303 | 438 | 247 |
| + Garagen-PV ow15 ohne Speicher | 6980 | 1650 | 11153 | 76 | 0 | 0 | 232 | 2286 | 19 | 177 |
| + Na-Speicher + Garagen-PV ow15 | 7162 | 1231 | 10344 | 83 | 2711 | 143 | 74 | 2286 | 438 | 246 |

Monatswirkung „+ Na-Speicher (ohne Garagen-PV)“ gegenüber Bestand [kWh]:

| | Jan | Feb | Mär | Apr | Mai | Jun | Jul | Aug | Sep | Okt | Nov | Dez |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| weniger_bezug_kwh | -4 | 64 | 87 | 12 | 3 | 0 | 0 | 0 | 12 | 83 | 22 | -16 |
| weniger_einsp_kwh | 8 | 113 | 147 | 57 | 43 | 37 | 38 | 41 | 54 | 123 | 36 | 0 |
| victron_entladen_kwh | 16 | 139 | 330 | 305 | 270 | 240 | 246 | 275 | 310 | 272 | 47 | 0 |

Monatswirkung „+ Na-Speicher + Garagen-PV ow10“ gegenüber Bestand [kWh]:

| | Jan | Feb | Mär | Apr | Mai | Jun | Jul | Aug | Sep | Okt | Nov | Dez |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| weniger_bezug_kwh | 31 | 104 | 94 | 12 | 3 | 0 | 0 | 0 | 12 | 99 | 69 | 14 |
| weniger_einsp_kwh | 8 | 74 | -25 | -211 | -280 | -309 | -278 | -229 | -150 | 30 | 31 | 0 |
| victron_entladen_kwh | 48 | 197 | 357 | 304 | 268 | 239 | 244 | 273 | 311 | 326 | 116 | 28 |

### Entlade-Priorität: Victron zuerst vs. Sungrow zuerst

| Priorität | Szenario | Bezug [kWh] | Einspeisung [kWh] | Zyklen Na/a | Zyklen Sungrow/a |
|---|---|---|---|---|---|
| victron zuerst | + Na-Speicher (ohne Garagen-PV) | 1406 | 8327 | 129 | 82 |
| victron zuerst | + Na-Speicher + Garagen-PV ow10 | 1232 | 10361 | 143 | 75 |
| sungrow zuerst | + Na-Speicher (ohne Garagen-PV) | 1406 | 8514 | 20 | 235 |
| sungrow zuerst | + Na-Speicher + Garagen-PV ow10 | 1238 | 10520 | 28 | 234 |

### E-Auto VW ID.4: Ladestrategien

15000 km/a, davon 67% zu Hause geladen, 18.0 kWh/100 km (**Annahme**) + 10% Ladeverluste → **1981 kWh/a an der Wallbox** (Winter +20%, Sommer −20%). Auto werktags 7–17 Uhr weg (**offen**). Bestand = jeweils gleiche Ladestrategie ohne Zusatzsystem.

| Ladestrategie | Szenario | Auto [kWh] | davon PV-Überschuss [kWh] | Netzbezug [kWh] | Autarkie [%] | Δ Bezug [kWh] | €/a ggü. Bestand | Zyklen Na/a |
|---|---|---|---|---|---|---|---|---|
| A: abends 11 kW, Speicher dürfen ins Auto | Bestand | 1981 | 0 | 1669 | 76 | 0 | 0 | 0 |
| A: abends 11 kW, Speicher dürfen ins Auto | + Na-Speicher (ohne Garagen-PV) | 1981 | 0 | 1406 | 80 | 263 | 29 | 129 |
| A: abends 11 kW, Speicher dürfen ins Auto | + Garagen-PV ow10 ohne Speicher | 1981 | 0 | 1650 | 76 | 19 | 178 | 0 |
| A: abends 11 kW, Speicher dürfen ins Auto | + Na-Speicher + Garagen-PV ow10 | 1981 | 0 | 1232 | 83 | 438 | 247 | 143 |
| B: abends 4,1 kW, Speicher dürfen ins Auto | Bestand | 1981 | 0 | 1669 | 76 | 0 | 0 | 0 |
| B: abends 4,1 kW, Speicher dürfen ins Auto | + Na-Speicher (ohne Garagen-PV) | 1981 | 0 | 1406 | 80 | 263 | 27 | 139 |
| B: abends 4,1 kW, Speicher dürfen ins Auto | + Garagen-PV ow10 ohne Speicher | 1981 | 0 | 1650 | 76 | 19 | 178 | 0 |
| B: abends 4,1 kW, Speicher dürfen ins Auto | + Na-Speicher + Garagen-PV ow10 | 1981 | 0 | 1232 | 83 | 437 | 245 | 154 |
| C: abends 11 kW, Speicher gesperrt | Bestand | 1981 | 0 | 2703 | 61 | 0 | 0 | 0 |
| C: abends 11 kW, Speicher gesperrt | + Na-Speicher (ohne Garagen-PV) | 1981 | 0 | 2651 | 63 | 53 | -15 | 92 |
| C: abends 11 kW, Speicher gesperrt | + Garagen-PV ow10 ohne Speicher | 1981 | 0 | 2689 | 61 | 15 | 177 | 0 |
| C: abends 11 kW, Speicher gesperrt | + Na-Speicher + Garagen-PV ow10 | 1981 | 0 | 2540 | 65 | 164 | 187 | 102 |
| D: PV-Überschuss (werktags 7–17 weg) | Bestand | 1959 | 936 | 1700 | 76 | 0 | 0 | 0 |
| D: PV-Überschuss (werktags 7–17 weg) | + Na-Speicher (ohne Garagen-PV) | 1960 | 926 | 1445 | 80 | 255 | 32 | 90 |
| D: PV-Überschuss (werktags 7–17 weg) | + Garagen-PV ow10 ohne Speicher | 1959 | 936 | 1685 | 76 | 15 | 177 | 0 |
| D: PV-Überschuss (werktags 7–17 weg) | + Na-Speicher + Garagen-PV ow10 | 1960 | 926 | 1281 | 82 | 419 | 247 | 102 |
| E: PV-Überschuss + 2 Homeoffice-Tage | Bestand | 1958 | 1092 | 1567 | 77 | 0 | 0 | 0 |
| E: PV-Überschuss + 2 Homeoffice-Tage | + Na-Speicher (ohne Garagen-PV) | 1963 | 1090 | 1414 | 80 | 153 | 8 | 88 |
| E: PV-Überschuss + 2 Homeoffice-Tage | + Garagen-PV ow10 ohne Speicher | 1958 | 1092 | 1552 | 78 | 15 | 177 | 0 |
| E: PV-Überschuss + 2 Homeoffice-Tage | + Na-Speicher + Garagen-PV ow10 | 1963 | 1090 | 1252 | 82 | 315 | 223 | 99 |

### Sensitivität Haushaltsverbrauch (Platzhalterprofil skaliert)

| | Bezug Bestand [kWh] | Δ Bezug Speicher [kWh] | Δ Bezug Speicher+GaragePV [kWh] | Δ Bezug nur GaragePV [kWh] | Zyklen/a Na | €/a Speicher | €/a Speicher+GaragePV | €/a nur GaragePV |
|---|---|---|---|---|---|---|---|---|
| Haushalt 4.000 kWh + ID.4 abends | 1197 | 164 | 310 | 11 | 123 | 7 | 218 | 176 |
| Haushalt 5.000 kWh + ID.4 abends (Default) | 1669 | 263 | 438 | 19 | 129 | 29 | 247 | 178 |
| Haushalt 7.000 kWh + ID.4 abends | 2754 | 468 | 730 | 39 | 139 | 75 | 314 | 183 |

## 5. Frostschutz Batteriebox

Zellmaße/-masse **Annahme**. Auslegung T_außen -16.0 °C, T_soll 5.0 °C. Jahresenergie mit PVGIS-T2m + 3.0 K Garagen-Offset (24-h-Mittel).

| Dämmung [mm] | Box außen [m] | UA [W/K] | Verlust Auslegung [W] | Heizung empf. [W] | Heizenergie [kWh/a] | Auskühlen 15→5 °C bei −10 °C [h] |
|---|---|---|---|---|---|---|
| 40 | 1.47×0.66×0.54 | 4.342 | 91.2 | 180 | 11.4 | 4.7 |
| 60 | 1.51×0.70×0.58 | 3.06 | 64.3 | 130 | 8.0 | 6.7 |
| 80 | 1.55×0.74×0.62 | 2.425 | 50.9 | 100 | 6.4 | 8.4 |
| 100 | 1.59×0.78×0.66 | 2.048 | 43.0 | 90 | 5.4 | 10.0 |
| 120 | 1.63×0.82×0.70 | 1.8 | 37.8 | 80 | 4.7 | 11.3 |

## 6. DC-Vorbemessung (Elektrofachkraft prüft)

| Kreis | I_Betrieb [A] | Sicherung [A] | Querschnitt [mm²] | Länge einf. [m] | ΔU [V] | ΔU [%] | bei U [V] | Hinweis |
|---|---|---|---|---|---|---|---|---|
| Sammelschiene -> MultiPlus-II | 106.4 | 125 | 35 | 3.0 | 0.32 | 0.81 | 40.0 | Spitze 9000 W -> 239 A kurzzeitig; Victron-Handbuch-Empfehlung (Sicherung/Querschnitt) hat Vorrang |
| je Pack (BMS) -> Sammelschiene | 106.4 | 125 | 35 | 1.5 | 0.16 | 0.41 | 40.0 | Sicherung direkt am Pack-Pluspol, hohes Ausschaltvermögen (Class-T/NH-DC), JK-BMS 200 A Dauer prüfen |
| MPPT -> Sammelschiene | 35.0 | 50 | 10 | 2.0 | 0.25 | 0.62 | 40.0 | Sicherung batterieseitig |
| PV-String (3 in Reihe) -> MPPT | 12.85 | – | 6 | 15.0 | 1.14 | 1.45 | 78.9 | Solarkabel; 2 Strings parallel -> keine Stringsicherung nötig (<= 2); DC-Trennschalter >= 124 V DC |

Prospektiver Kurzschlussstrom Sammelschiene (Ri-Annahme 0.5 mΩ/Zelle): ≈ 10.7 kA → Sicherungen mit DC-Ausschaltvermögen deutlich darüber (Class-T ≥ 20 kA o. ä.).
