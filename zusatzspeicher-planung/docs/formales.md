# Formales (Deutschland, Stand der Planung Dez. 2026)

> Keine Rechtsberatung. Die Regeln (EEG, EnWG §14a, Solarspitzengesetz) haben sich 2023–2025 mehrfach geändert.
> Jeden Punkt vor der Umsetzung gegen den aktuellen Gesetzestext und die TAB des Netzbetreibers prüfen.

## 1. Netzbetreiber-Anmeldung

| Punkt | Inhalt | Wer |
|---|---|---|
| Netzbetreiber | Leipzig-Gundorf → vermutlich **Netz Leipzig GmbH** (offen, Rechnung oder Zähler prüfen) | Betreiber |
| Was anmelden | **Erweiterung** der Kundenanlage: (a) neue PV-Erzeugungseinheit Garage (≈ 2,4 kWp, DC am Victron), (b) **Stromspeicher** (Victron MP-II, 5 kVA, begrenzt auf 4,6 kVA, ≈ 20 kWh) | EFK reicht ein |
| Wann | **vor** dem Netzanschluss bzw. vor dem Bau (Anmeldung/Netzanschlussbegehren). Inbetriebsetzungsanzeige nach der Installation | EFK |
| Unterlagen (typisch) | Antragsformulare des NB (Datenblatt Erzeugungsanlage/Speicher nach VDE-AR-N 4105, Anhang E), **Einheitenzertifikat** und **NA-Schutz-Zertifikat** des MultiPlus-II, Datenblätter, Übersichtsschaltplan, Lageplan, Inbetriebsetzungsprotokoll (4105 Anh. E.8) | EFK |
| Wer darf | nur ein im Installateurverzeichnis eines Netzbetreibers eingetragener Installateur (NAV §13) | – |

## 2. Zertifikate prüfen (VDE-AR-N 4105:2018-11)

| Gerät | benötigt | Status |
|---|---|---|
| Victron MultiPlus-II 48/5000 | Einheitenzertifikat + NA-Schutz (integriert) für 4105 | Victron führt 4105-Zertifikate für den MP-II. **Aktuelle Version im ZEREZ-Register prüfen** (offen) |
| Victron SmartSolar MPPT | kein Netzanschluss (DC) → kein 4105-Zertifikat nötig | – |
| Deye SUN-…-LP3 (Alternative) | Einheitenzertifikat 4105 | ZEREZ prüfen (offen) |
| JK-BMS / Na-Zellen | kein Netzzertifikat. Für die Batterie selbst fordert der NB i. d. R. nichts, Versicherer evtl. schon | – |
| Bestand Sungrow SH10RT | vorhanden (Bestand) | – |

Schwelle zentraler NA-Schutz: Σ S_Amax > 30 kVA. Bestand 10 + Victron 4,6 + EZ1 0,8 ≈ 15,4 kVA → **integrierter
NA-Schutz genügt**.

## 3. Schieflast (einphasiger Wechselrichter)

- VDE-AR-N 4105: Einphasig angeschlossene Erzeugungsanlagen und Speicher dürfen **je Außenleiter höchstens
  4,6 kVA** haben, und die **Unsymmetrie zwischen den Außenleitern** darf 4,6 kVA nicht überschreiten
  (Einspeisung **und** Bezug/Laden beim Speicher).
- MultiPlus-II 48/5000 hat 5 kVA Nennleistung → in VEConfigure bzw. beim Grid Code **auf ≤ 4,6 kVA begrenzen**
  und das so im Antrag angeben.
- **Balkon-EZ1 (bis 800 VA) auf eine andere Phase** als den Victron legen. Sonst ergeben sich 4,6 + 0,8 =
  5,4 kVA auf einer Phase.
- Der Sungrow speist symmetrisch und trägt nicht zur Schieflast bei.
- Alternative ohne Schieflast-Thema: 3 × MultiPlus-II 48/3000 (3-phasig) oder der Deye LV 3-ph (siehe
  README, Vergleich).

## 4. Marktstammdatenregister (MaStR)

- Registrierung **binnen 1 Monat nach Inbetriebnahme**: (a) neue **Solaranlage** Garage als eigene EEG-Anlage
  bzw. Einheit, (b) **Stromspeichereinheit** (Victron + Na-Speicher; nutzbare Kapazität angeben).
- Der Betreiber ist schon registriert (Bestand) → Einheiten ergänzen. Die Daten müssen zur NB-Meldung passen.
- Ohne MaStR-Eintrag entfällt der Vergütungsanspruch (Sanktionen nach EEG).

## 5. EEG / Solarspitzengesetz / §14a

| Thema | Bedeutung hier | Status |
|---|---|---|
| Solarspitzengesetz (in Kraft 25.02.2025) | Für **neue** PV-Anlagen: keine Vergütung in Stunden mit negativen Börsenpreisen. Ohne intelligentes Messsystem und Steuerbox ist die **Einspeisung auf 60 % der Modulleistung begrenzt**. Bei 2,4 kWp an einem Speicher praktisch irrelevant | prüfen |
| Ausschließlichkeit Speicher | Der Speicher wird nur aus PV geladen (die Steuerung lädt **nie** aus dem Netz). Damit bleibt eingespeister Speicherstrom grundsätzlich EEG-fähig. Mischbetrieb (Netzladen) erst nach Abgrenzungs-/Pauschaloption des EEG 2025 und mit Messkonzept des NB | prüfen |
| §14a EnWG (steuerbare Verbrauchseinrichtung) | Gilt für Speicher mit **Netzbezugsleistung > 4,2 kW**. Der MP-II-Lader (70 A × bis 64 V ≈ 4,5 kW DC) kann darüber liegen → **Ladestrom begrenzen** (z. B. 55 A) und dokumentieren, oder bewusst §14a nutzen (reduziertes Netzentgelt, dafür Steuerbarkeit) | mit NB klären |
| Zusammenfassung von Anlagen (§24 EEG) | Garagen-PV mehr als 12 Monate nach der Hauptanlage → eigener Vergütungssatz und eigene Leistungsgrenzen | – |
| Steuer | PV ≤ 30 kWp je Einheit ertragsteuerfrei (§3 Nr. 72 EStG). Nullsteuersatz für Lieferung und Installation von PV-Komponenten **und Speichern** an Betreiber (§12 Abs. 3 UStG). Gilt auch für Zellen und BMS, wenn sie als Speicherkomponente geliefert werden → Rechnung prüfen | prüfen |

## 6. Versicherung

- **Wohngebäude-/Hausratversicherung** vorab schriftlich informieren (Gefahrerhöhung, §23 ff. VVG): selbst
  gebauter Batteriespeicher (≈ 20 kWh, Na-Ionen) in der Garage, zusätzliche PV.
- Die Frage nach Bauart und Zertifikaten (IEC 62619 / VDE-AR-E 2510-50) ist zu erwarten. Bei einem DIY-Speicher
  fehlen diese. Mitnehmen: Datenblatt der Zellen (Na-Ionen gelten als thermisch gutmütiger als NMC), BMS,
  Sicherungskonzept, Box, Rauchmelder, Prüfprotokoll der EFK.
- Optional: PV-/Elektronikversicherung für die neue Anlage. Haftpflicht für den Anlagenbetrieb klären (oft in
  der Privathaftpflicht enthalten, bis zu einer kWp-Grenze).
- Bau: PV auf Garagendach in Sachsen i. d. R. verfahrensfrei. Aufständerung und Abstandsflächen zur Grenze bei
  Grenzgarage prüfen.

## 7. Checkliste Reihenfolge

1. Fragen A1–A5 aus `offene_fragen.md` klären → Entscheidung
2. Elektrofachkraft finden, Konzept (dieses Repo) durchgehen
3. Versicherung informieren
4. Anmeldung beim NB durch die EFK, Zusage abwarten
5. Aufbau (Eigenleistung DC und Mechanik), Anschluss und Prüfung durch die EFK
6. Inbetriebsetzung, Protokoll an den NB
7. MaStR-Einträge (≤ 1 Monat)
8. Steuerung erst nach den Fail-Safe-Tests scharf schalten (`steuerung.md` §5)
