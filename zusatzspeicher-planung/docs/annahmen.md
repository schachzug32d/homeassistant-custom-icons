# Annahmen und Datenlage

Status: **belegt** = Vorgabe des Betreibers, Bestand, Messung oder abgerufene Quelle ·
**Annahme** = plausibler Planungswert, muss ersetzt werden · **offen** = unbekannt, nur Platzhalter.
Alle Werte stehen parametrisch in `calc/config.yaml`. Werte, die aus Erinnerung an Herstellerdatenblätter
stammen und **nicht live geprüft** wurden (kein Zugriff auf die Herstellerseiten), sind als Annahme markiert.

| # | Größe | Wert | Status | Quelle / Bemerkung | Einfluss |
|---|---|---|---|---|---|
| Z1 | Zelle Nennspannung / Kapazität | 3,0 V / 210 Ah | belegt | Hakadi-Angabe (Betreiber) | – |
| Z2 | Zyklen | 4000+ | belegt | Hersteller, Bedingungen (DoD, C-Rate, T) unbekannt | Lebensdauer |
| Z3 | Kapazität bei −20 °C | 90 % | belegt | Hersteller | Frostschutz |
| Z4 | Lade-/Entladeschluss | 4,0 / 1,5 V | **Annahme** | Vorgabe Betreiber für die Rechnung, Datenblatt fehlt | **hoch:** Spannungsfenster, Serienzahl |
| Z5 | Ruhespannungskurve (OCV) | stark geneigt, 14 Stützstellen | **Annahme** | typische Na-Ionen-Form (Schichtoxid/Hard Carbon), keine Messung | **hoch:** nutzbare kWh je Variante |
| Z6 | Max. Lade-/Entladestrom | 105 A (0,5 C) | offen | – | Leistung, Sicherung |
| Z7 | Lade-Temperaturbereich | 0…45 °C | offen | konservativ wie Li-Ion | **hoch:** Heizung ja/nein |
| Z8 | Maße / Masse | 174×72×207 mm / 4,5 kg | offen | Analogie LFP-Prismatik bzw. ~140 Wh/kg | Box, Statik Regal |
| Z9 | Innenwiderstand | 0,5 mΩ | offen | – | Kurzschlussstrom, Spannungseinbruch |
| W1 | MP-II 48/5000 DC-Fenster | 38–66 V | **Annahme** | Victron-Datenblatt (aus Erinnerung) | **hoch** |
| W2 | MP-II max. Ladespannung | 64 V | **Annahme** | Vorgabe Betreiber „~64 V“, zu verifizieren (VEConfigure-Grenze/DVCC-CVL) | 16S-Obergrenze |
| W3 | MP-II Leistung | 5000 VA / 4000 W (25 °C), Spitze 9 kW, Lader 70 A, Leerlauf ≈ 18 W | **Annahme** | Victron-Datenblatt (aus Erinnerung) | Sicherung, Simulation |
| W4 | Reserve Spannungseinbruch | 2 V | Annahme | 106 A × (16 × 0,5 mΩ + Leitungen) ≈ 1–1,5 V | untere Grenze |
| W5 | Deye LV 3-ph DC-Fenster | 40–60 V | **Annahme** | Deye-Datenblatt (aus Erinnerung) | Alternativvergleich |
| W6 | Wirkungsgrade WR / Lader / MPPT / Zelle | 0,94 / 0,93 / 0,97 / 0,95 | Annahme | typische Werte, Teillast schlechter | Simulation |
| B1 | JK Inverter-BMS max. Serie | 16S | **Annahme** | Typbezeichnung PB2A16S… | **hoch:** schließt 17S/18S aus |
| B2 | JK-BMS Na-Ionen-tauglich (1,5–4,0 V einstellbar) | ? | offen | – | **K.-o.-Kriterium** |
| M1 | Modul Eging EG-M54-HLV 400 W: Maße | 1722 × 1134 × 30 mm | **Annahme** | typisches 54-Zellen-Halbzellenformat | Belegung |
| M2 | Modul elektrisch | Voc 37,3 V, Vmp 31,2 V, Isc 13,7 A, TK Voc −0,27 %/K | **Annahme** | typisch für die Klasse, **vom Typenschild übernehmen** | String-Auslegung |
| M3 | Zelltemperatur min/max | −15 °C / 70 °C | belegt/Annahme | −15 °C Vorgabe Betreiber; PVGIS-Luft-Minimum 2019–23: −19 °C | Voc kalt |
| P1 | PV-Erträge stündlich | PVGIS 5.3, SARAH3, 2019–2023, 14 % Verluste | **belegt** | re.jrc.ec.europa.eu, abgerufen 2026-12-14, `data/pvgis/` | Simulation |
| P2 | Hauptdach | 2 × 8 kWp, Azimut 80°/260°, 31° | belegt / **Annahme** | Aufteilung 50/50 angenommen | Simulation |
| P3 | Balkon EZ1 | 0,8 kWp, Süd 15°, max. 800 W | offen | Modulleistung/Ausrichtung unbekannt | gering |
| G1 | Garage | 7 × 4 m, Attika 20 cm | belegt | Betreiber | – |
| G2 | Ausrichtung der Garage (Längsachse) | N–S | **offen** | – | Belegung (± 1 Modul) |
| G3 | Attika-Breite / Randabstand | 0,20 m / ≥ 0,30 m | Annahme | Randabstand wird i. d. R. vom Montagesystem (Windsog) vorgegeben | Belegung |
| G4 | Verschatteter Streifen Süd | 1,0 m | **offen** | „Südseite verschattet“ | Belegung |
| G5 | Tragreserve Dach | – | **offen** | Statik | Ballast, Machbarkeit |
| S1 | Sungrow SBR128 nutzbar / Leistung | 12,8 kWh × 95 % / 6,4 kW | Annahme | SoC-Min 5 % angenommen; Leistung prüfen | Simulation |
| L1 | Lastprofil | synthetisch, 5000 kWh/a, kein E-Auto | **offen (Platzhalter)** | `calc/lastprofil.py` | **sehr hoch:** Ergebnis Energiebilanz |
| EV1 | E-Auto | VW ID.4, 15.000 km/a, 2/3 zu Hause | belegt | Betreiber | **hoch** |
| EV2 | Verbrauch ID.4 | 18 kWh/100 km Jahresmittel ab Akku, Winter +20 %, Sommer −20 % | **Annahme** | typischer Realverbrauch 16–21 kWh/100 km; eigenen Wert aus dem Fahrzeug/der App eintragen | Bedarf ≈ 1.980 kWh/a |
| EV3 | Ladeverluste | 10 % | Annahme | AC 11 kW; bei 4,1 kW eher höher | Bedarf |
| EV4 | Ladeleistung | max. 11 kW, min. 4,1 kW (6 A, 3-phasig) | belegt-ish / Annahme | ID.4-Bordlader 11 kW; Mindeststrom bzw. Phasenumschaltung der AC22E offen | Überschussladen |
| EV5 | Anwesenheit Auto | werktags 7–17 Uhr weg, Wochenende zu Hause | **offen** | – | **hoch** für Überschussladen |
| EV6 | Akku ID.4 | 77 kWh nutzbar (Pro) | Annahme | Pure: 52 kWh | Puffer für Überschussladen |
| F1 | Garagentemperatur | 24-h-Mittel außen + 3 K | Annahme | unbeheizte, angebaute Garage | Heizenergie |
| F2 | Auslegungs-Außentemperatur | −16 °C | Annahme | Normaußentemperatur Leipzig ca. −14…−16 °C (DIN/TS 12831-1, prüfen) | Heizleistung |
| E1 | Belastbarkeit Cu-Leitungen | Tabelle in config | Annahme | konservativ, EFK prüft nach VDE 0298-4 | Querschnitt |
| €1 | Strompreis / Einspeisevergütung | 0,32 / 0,08 €/kWh | **offen** | Platzhalter, eigenen Tarif eintragen | Wirtschaftlichkeit |
