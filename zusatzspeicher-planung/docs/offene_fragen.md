# Offene Fragen

Sortiert nach Einfluss auf die Entscheidung. ☐ = offen. Wenn eine Frage beantwortet ist: Wert in
`calc/config.yaml` eintragen, `docs/annahmen.md` auf „belegt“ setzen und `python -m calc.run_all` ausführen.

## A. Entscheidungsrelevant (vor jedem Kauf klären)

1. ☐ **Realer Verbrauch und Lastprofil.** Ein Jahr Stundenwerte des Hausverbrauchs aus HA exportieren
   (`data/README.md`). Gibt es eine Wärmepumpe? Wann lädt das E-Auto (tagsüber per PV-Überschuss oder abends)?
   → *Das entscheidet, ob der Zusatzspeicher überhaupt etwas bringt* (siehe Sensitivität in `ergebnisse.md` §3).
1b. ☐ **E-Auto ID.4:** realer Verbrauch (kWh/100 km laut Fahrzeug oder Wallbox-Zählerstand je Jahr), Akkuvariante
   (Pure 52 / Pro 77 kWh), **wann das Auto zu Hause steht** (Arbeitszeiten, Homeoffice-Tage), wie heute geladen
   wird (sofort, abends, PV-Überschuss).
1c. ☐ **Darf der Sungrow-Speicher heute in die AC22E entladen?** Einstellung in iSolarCloud oder EMS prüfen.
   Laut Simulation ist das der größte kostenlose Hebel (≈ 1.000 kWh/a Netzbezug, Fall A vs. C). Kann die AC22E
   beim Überschussladen 1-/3-phasig umschalten (Mindestleistung 1,4 statt 4,1 kW)?
2. ☐ **Zelldatenblatt Hakadi Na-Ion 3 V/210 Ah:** Lade- und Entladeschlussspannung, OCV-Kurve, Lade- und
   Entladeströme (dauernd/Puls), Lade-Temperaturbereich, Maße, Masse, Innenwiderstand, Anzugsmoment,
   Verspannvorgabe, Zertifikate (UN38.3, IEC 62619).
3. ☐ **JK Inverter-BMS + Na-Ionen:** Lassen sich die Zellgrenzen 1,5/2,5…4,0 V einstellen (Firmware)? Max. 16S?
   Werden SoC und OCV für Na-Ionen richtig gerechnet (sonst falsche SoC-Werte → Coulomb-Zählung nutzen)?
   Gibt es Vorlade- und Heizausgang? CAN-Protokoll zum Victron (Pylontech-kompatibel?).
4. ☐ **Victron MP-II 48/5000 verifizieren:** DC-Fenster, max. einstellbare Ladespannung (64 V?),
   Low-Battery-Shutdown/Restart einstellbar bis 40 V?, Sicherung/Querschnitt laut Handbuch, RCD-Typ,
   4105-Zertifikat aktuell (ZEREZ).
5. ☐ **Statik Garagendach:** zulässige Zusatzlast (Module ≈ 12 kg/m² + Ballast) und Zustand der Dachhaut.

## B. Auslegung PV Garage

6. ☐ Ausrichtung der Garage: Liegt die 7-m-Seite N–S oder O–W? Genauer Azimut?
7. ☐ Wer oder was verschattet die Südseite (Haus, Baum, Nachbar)? Wie tief, zu welchen Monaten und Uhrzeiten?
   (Foto oder Skizze genügt.)
8. ☐ Attika: genaue Höhe und Breite, Material, Dachaufbau (Bitumen, Folie, Kies?)
9. ☐ Modul: Werte vom Typenschild des Eging EG-M54-HLV (Voc, Vmp, Isc, Imp, TK, Maße). Oder ein anderes,
   kleineres oder größeres Format, das die Fläche besser füllt?
10. ☐ Ist die Garage angebaut oder ein separates Gebäude? (Potentialausgleich, SPD, Zuleitung)

## C. Bestand

11. ☐ Aufteilung des Hauptdachs: kWp Ost/West, Stringplan am SH10RT
12. ☐ Sungrow: eingestellter Min-SoC, Lade- und Entladeleistung SBR128 (Datenblatt), Backup-Funktion aktiv?
13. ☐ Balkon-EZ1: Modulleistung, Ausrichtung, angeschlossene Phase
14. ☐ Netzbetreiber bestätigen (Gundorf → vermutlich Netz Leipzig GmbH), Zählertyp (iMSys vorhanden?),
    EEG-Inbetriebnahmedatum der Hauptanlage (Vergütungssatz)

## D. Steuerung

15. ☐ Victron-Registerliste zur installierten Venus-OS-Version: Unit-IDs (vebus 227/228, Batterie),
    Register 37/38/39, Vorzeichen von Register 37, Skalierung von Register 12
16. ☐ Dauer des ESS-Mode-3-Watchdogs (Rückfall bei fehlendem Sollwert) und das Verhalten des Multi ohne GX
17. ☐ Ist ESS Mode 3 ohne Victron-Netzzähler zulässig, oder verlangt der ESS-Assistent einen Zähler?
18. ☐ Sungrow-HA-Integration: Entity-Namen, **Vorzeichen** (Netz, Batterie), Abfrageintervall
    (Totzeit für die Regelung)

## E. Formales / Wirtschaft

19. ☐ Strompreis, Einspeisevergütung Bestand und Neuanlage
20. ☐ Rückmeldung der Gebäudeversicherung zum DIY-Speicher in der Garage
21. ☐ Klärung mit dem Netzbetreiber: §14a-Einstufung (AC-Ladeleistung des Victron), Messkonzept, 60-%-Regel oder
    Steuerbox für die neue PV
