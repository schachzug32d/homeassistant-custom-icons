# Zusatzspeicher (Natrium-Ionen, DIY) + PV Garagendach – Planung

Planungs-Repo für ein zweites, eigenständiges 48-V-Speichersystem neben der bestehenden Sungrow-Anlage
(SH10RT + SBR128, 16 kWp O/W) in Leipzig-Gundorf. **Planung und Auslegung, keine Bau- oder Bestellanleitung.**

```
calc/      Python-Rechnungen, Parameter in calc/config.yaml, Tests in calc/tests/
data/      PVGIS-Stundenreihen (belegt), Platzhalter Lastprofil (HA-Import)
docs/      übersicht · annahmen · offene_fragen · steuerung · elektrik · formales · ergebnisse (generiert)
ha/        Home-Assistant-Pakete (Entwurf): Victron-Modbus, Steuerung, Frostschutz
bom.csv    Stückliste (Preise leer, solange keine Quelle mit Datum vorliegt)
```

```bash
pip install -r requirements.txt
python -m pytest            # 32 Tests
python -m calc.run_all      # schreibt docs/ergebnisse.md neu
```

> **Grundregel:** Kein Datenblattwert ist erfunden. Fehlende Werte sind in `docs/annahmen.md` als **Annahme**
> oder **offen** markiert und in `docs/offene_fragen.md` gesammelt. Victron-, Deye- und Modulwerte stammen
> aus der Erinnerung an die Datenblätter und sind **nicht live verifiziert**. Das Zelldatenblatt fehlt ganz.
> PV-Erträge sind echte PVGIS-Daten. Das **Lastprofil ist ein Platzhalter**.

---

## Ergebnisse auf einen Blick (Default-Parameter, Details: [`docs/ergebnisse.md`](docs/ergebnisse.md))

### 1. Spannungsfenster → 16S × 2 Packs

| | 15S | **16S** | 17S | 18S |
|---|---|---|---|---|
| Zellfenster am MP-II (38 V + 2 V Reserve … 64 V) | 2,67–3,95 V | **2,50–3,95 V** | 2,35–3,76 V | 2,22–3,56 V |
| Packs/Zellen für 20–25 kWh | 3/45 (28 kWh, zu groß) | **2/32 (20,2 kWh)** | 2/34 (21,4) | 2/36 (22,7) |
| nutzbar | 25,0 kWh | **18,9 kWh (94 %)** | 19,1 kWh (89 %) | 17,9 kWh (79 %) |
| JK Inverter-BMS (≤ 16S) | ja | **ja** | nein | nein |

- 16S nutzt die Zelle oben bis 3,95 V voll aus (16 × 3,95 = 63,2 V < 64 V). Unten liegt die Grenze bei 2,5 V
  (40 V), weil der Wechselrichter vorher abschaltet. Laut angenommener OCV-Kurve fehlen dadurch nur ≈ 10 % SoC.
- 17S bringt rechnerisch +0,2 kWh, braucht aber ein anderes BMS. 18S verliert oben zu viel.
- Deye LV (40–60 V, Annahme): 16S nur 16,6 kWh nutzbar, weil die Ladespannung oben auf 3,75 V/Zelle begrenzt.
- **Das hängt komplett an zwei Annahmen:** Zellgrenzen 1,5–4,0 V und Form der OCV-Kurve.

### 2. PV Garagendach → ≈ 2,4 kWp, O/W 10°

| Variante | Module | kWp | spez. Ertrag (PVGIS) | Ertrag |
|---|---|---|---|---|
| flach 0° | 6 | 2,4 | 909 kWh/kWp | ≈ 2.180 kWh/a |
| **O/W 10°** | 6 | 2,4 | 902 kWh/kWp | ≈ 2.170 kWh/a |
| O/W 15° | 6 | 2,4 | 895 kWh/kWp | ≈ 2.150 kWh/a |

- Begrenzend ist die Fläche. Nach Attika (20 cm), Randabstand (Attika-Schatten bei 15° Sonnenhöhe ≈ 0,37 m) und
  1 m verschattetem Südstreifen bleiben ≈ 2,85 × 5,2 m. Darauf passen **6 Module** (1 O/W-Doppelreihe à 3 + 3).
  Das gilt unabhängig von der Variante. Erst ab ≈ 1,5 m Südschatten sind es nur noch 4.
- Flach und 10° liefern praktisch gleich viel (PVGIS berücksichtigt keinen Schmutz und keinen Schnee, das bevorzugt
  0°). **Empfehlung O/W 10°:** selbstreinigend, geringe Windlast, gleiche Modulzahl. 15° bringt nichts.
- Strings: **3S2P an SmartSolar MPPT 150/35**: Voc(−15 °C) 124 V < 150 V, Vmp(70 °C) 79 V > 63 V + 5 V.
  4 Module in Reihe gehen an 150 V **nicht** (165 V kalt). Laut Modul-Annahme sind 2 Strings parallel ohne
  Stringsicherung zulässig.

### 3. Energiebilanz → mit dem ID.4 hilft der Speicher etwas, aber wenig

Mittel aus 5 Wetterjahren. Haushalt 5.000 kWh/a (Platzhalter). Dazu der **VW ID.4: 15.000 km/a, 2/3 zu Hause
geladen, 18 kWh/100 km (Annahme) + 10 % Ladeverluste ≈ 1.980 kWh/a** an der Wallbox, Default abends ab 18 Uhr:

| Szenario | Netzbezug | Δ Bezug | Wert/Jahr* |
|---|---|---|---|
| Bestand (16 kWp + 12,8 kWh) | 1.669 kWh (Autarkie 76 %) | – | – |
| + Na-Speicher 18,9 kWh | 1.406 kWh | −263 kWh | ≈ +29 € |
| + nur Garagen-PV (einfacher Netz-WR) | 1.650 kWh | −19 kWh | ≈ +178 € (fast alles Einspeisung) |
| + Na-Speicher + Garagen-PV O/W 10° | 1.232 kWh | −438 kWh | ≈ +247 € |

\* ΔBezug × 0,32 € − ΔEinspeisung × 0,08 € – beide Preise sind **Platzhalter**.

Gegenüber der reinen Garagen-PV bringt der Speicher also ≈ **+70 €/a**. Über 15 Jahre wären das ≈ 1.000 €. Mehr
sollten Zellen, BMS, MultiPlus-II, GX, Box und Schutztechnik zusammen nicht kosten, damit es sich rechnet
(Kosten bewusst nicht geschätzt, siehe `bom.csv`).

**Ladestrategien ID.4** (Netzbezug Bestand → mit Na-Speicher + Garagen-PV):

| Strategie | Bestand | + Na + Garage | davon Auto direkt aus PV-Überschuss |
|---|---|---|---|
| A: abends 11 kW, Hausspeicher dürfen ins Auto | 1.669 kWh | 1.232 kWh | – |
| B: abends 4,1 kW | 1.669 kWh | 1.232 kWh | – |
| **C: abends, Hausspeicher fürs Auto gesperrt** | **2.703 kWh** | 2.540 kWh | – |
| D: PV-Überschuss (Auto werktags 7–17 Uhr weg) | 1.700 kWh | 1.281 kWh | ≈ 930 kWh |
| E: PV-Überschuss + 2 Homeoffice-Tage | 1.567 kWh | 1.252 kWh | ≈ 1.090 kWh |

- **Der größte Hebel kostet nichts:** Darf der **vorhandene** Sungrow-Speicher das Auto abends laden (A statt C),
  sinkt der Netzbezug um ≈ **1.030 kWh/a**. Das ist mehr als der Na-Speicher in jeder Variante bringt. Der
  SBR128 ist im Sommer nachts nicht ausgelastet, und die ≈ 5,4 kWh pro Tag fürs Auto passen hinein.
  → Einstellung in iSolarCloud/AC22E prüfen (offene Frage 1c).
- PV-Überschussladen bringt nur dann einen Vorteil, wenn das Auto tagsüber zu Hause steht (E). Steht es werktags
  nicht zu Hause, holt der Bestandsspeicher abends ebenso viel PV ins Auto.
- **Monate, in denen der Na-Speicher hilft:** Feb, Mär und Okt (je 60–90 kWh weniger Bezug), etwas im Apr, Sep
  und Nov. **Mai–Aug:** Nichts, der SBR128 reicht auch mit Auto. **Dez/Jan:** kein Überschuss. Der Na-Speicher
  macht 90–140 Vollzyklen/a, wenn er zuerst entlädt. Davon verdrängt er aber vor allem Sungrow-Zyklen. Mit
  „Sungrow zuerst“ sind es ≈ 20 bei gleichem Netzbezug.
- Haushalt 4.000/7.000 kWh statt 5.000 kWh: Der Na-Speicher bringt 164 bzw. 468 kWh/a (≈ 7 bzw. 75 €/a).

### 4. Steuerung → ein Regler (Sungrow), Victron als gesteuerter Verbraucher/Erzeuger

Victron in **ESS Mode 3** ohne eigenen Netzzähler. HA schreibt alle 10 s einen Sollwert aus der **Hauslast**
(Vorsteuerung, Rampe, Totband, Zeit- und SoC-Hysterese). Der Sungrow bleibt unverändert der einzige
Netzpunkt-Regler. Fail-Safe in 4 Ebenen: HA, VE.Bus-Watchdog, Node-RED-Heartbeat auf dem Cerbo, BMS. Wenn etwas
ausfällt, läuft der Bestand wie heute. → [`docs/steuerung.md`](docs/steuerung.md), [`ha/`](ha/)

### 5. Frostschutz → 80 mm Dämmung, 100 W Heizung, ≈ 6 kWh/a

Verlust bei −16 °C ≈ 51 W. Die Heizenergie ist vernachlässigbar. Ob überhaupt geheizt werden muss, entscheidet der
(unbekannte) Lade-Temperaturbereich der Zelle.

### 6. Elektrik → 106 A bei 40 V; 125 A Class-T je Pack und zum WR, 35 mm²

Jeder Pack-Abgang ist für den vollen Strom ausgelegt. Der Kurzschlussstrom liegt bei ≈ 10 kA (Annahme), deshalb
Sicherungen mit hohem DC-Ausschaltvermögen. Vorladung und Trennstellen sind vorgesehen. Die AC-Seite übernimmt
komplett die Elektrofachkraft. → [`docs/elektrik.md`](docs/elektrik.md)

### 7./8. Stückliste und Formales

[`bom.csv`](bom.csv) (36 Positionen, Preise leer). [`docs/formales.md`](docs/formales.md): Anmeldung beim NB durch
die EFK, MaStR binnen 1 Monat, Victron auf ≤ 4,6 kVA begrenzen, EZ1 auf eine andere Phase, §14a (AC-Ladeleistung
≤ 4,2 kW halten oder bewusst nutzen), Solarspitzengesetz, Versicherung informieren.

---

## Entscheidungsvorschlag

1. **Sofort und kostenlos:** Prüfen, ob der Sungrow-Speicher ins Auto (AC22E) entladen darf. Laut Rechnung
   spart das ≈ 1.000 kWh/a Netzbezug, mehr als jeder Zusatzspeicher.
2. **Vor jedem Kauf messen.** Ein Jahr Hausverbrauch aus HA exportieren (ohne Wallbox, die Wallbox wird separat
   modelliert), dazu den realen ID.4-Verbrauch und die Anwesenheitszeiten des Autos in `config.yaml` eintragen,
   dann `python -m calc.run_all` ausführen. Auch mit ID.4 bringt der Na-Speicher nach heutigem Stand nur
   ≈ 260 kWh/a (≈ 30 €/a). Zusammen mit der Garagen-PV ≈ 70 €/a mehr als die Garagen-PV allein.
3. **Garagen-PV ist das bessere Projekt.** ≈ 2,4 kWp O/W 10°, ≈ 2.170 kWh/a. Am günstigsten mit einem einfachen
   Netz-Wechselrichter, im 48-V-System nur, wenn der Speicher ohnehin kommt.
4. **Wenn der Speicher trotzdem kommt** (Notstrom über MP-II-AC-out, Autarkie, Hobby): **16S × 2 Packs, 32 Zellen,
   2 × JK Inverter-BMS, MultiPlus-II 48/5000 (auf 4,6 kVA begrenzt) + Cerbo GX + SmartSolar 150/35,
   Garagen-PV 3S2P.** Steuerung wie in `steuerung.md`, dabei **Sungrow zuerst entladen** lassen (gleicher
   Netzbezug, weniger Verluste), und der Na-Speicher darf das Auto mitversorgen. Victron ist dem Deye LV
   vorzuziehen: Das Spannungsfenster passt zu 16S, Mode 3 ist dokumentiert, und es entsteht kein zweiter
   Netzpunkt-Regler.
5. **K.-o.-Kriterien vor dem Zellkauf:** Zelldatenblatt und Na-Ionen-Tauglichkeit des JK-BMS (Fragen A2/A3).
