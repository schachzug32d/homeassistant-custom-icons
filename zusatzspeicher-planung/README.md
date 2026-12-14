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
python -m pytest            # 27 Tests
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

### 3. Energiebilanz → Zusatzspeicher bringt mit dem Platzhalter-Verbrauch fast nichts

Mittel aus 5 Wetterjahren, 5.000 kWh/a Platzhalter, kein E-Auto:

| Szenario | Netzbezug | Δ Bezug | Wert/Jahr* |
|---|---|---|---|
| Bestand (16 kWp + 12,8 kWh) | 723 kWh (Autarkie 86 %) | – | – |
| + Na-Speicher 18,9 kWh | 670 kWh | −53 kWh | **≈ −15 €** (Leerlauf und Verluste > Nutzen) |
| + nur Garagen-PV (einfacher Netz-WR) | 708 kWh | −15 kWh | ≈ +177 € (fast alles Einspeisung) |
| + Na-Speicher + Garagen-PV O/W 10° | 559 kWh | −164 kWh | ≈ +187 € |

\* ΔBezug × 0,32 € − ΔEinspeisung × 0,08 € – beide Preise sind **Platzhalter**.

**In welchen Monaten hilft der Speicher?** Fast nur **Okt/Nov und Feb/Mär** (Übergangszeit: noch Überschuss am Tag,
der über mehrere Tage gepuffert werden kann). **Apr–Sep:** Schon der Bestand hat im Stundenmodell ≈ 0 Netzbezug,
weil der SBR128 die Nächte deckt. Zusätzliche Kapazität verdrängt dann nur Sungrow-Zyklen (152 → 36/a). Lässt man
stattdessen den Sungrow zuerst entladen, macht der Na-Speicher nur ≈ 6 Vollzyklen/a. **Dez/Jan:** kein
Überschuss, also nichts zu speichern. Die 4000 Zyklen werden in keinem Fall ausgeschöpft. Die Lebensdauer
begrenzt dann die Kalenderalterung.

**Sensitivität** (das Ergebnis hängt am Verbrauch):

| Verbrauch | Δ Bezug nur Speicher | Wert nur Speicher | Zyklen/a |
|---|---|---|---|
| 4.000 kWh | 27 kWh | −20 €/a | 81 |
| 7.000 kWh | 128 kWh | ≈ 0 €/a | 111 |
| 5.000 + 2.500 kWh E-Auto **abends** | 347 kWh | +46 €/a | 141 |
| 5.000 + 5.000 kWh E-Auto **abends** | 1.130 kWh | +222 €/a | 179 |

Erst bei großen **Abend- und Nachtlasten** wird der Speicher sinnvoll genutzt. Ein E-Auto lädt man mit der AC22E
aber besser direkt tagsüber per PV-Überschuss. Das ist billiger als jeder Speicher.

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

1. **Jetzt nicht kaufen, erst messen.** Den realen Hausverbrauch (1 Jahr, stündlich) aus HA exportieren
   (`data/README.md`) und `python -m calc.run_all` neu rechnen. Mit dem Platzhalter (5.000 kWh/a, kein Nachtverbrauch)
   ist der Zusatzspeicher energetisch und wirtschaftlich **nicht** zu begründen: Der SBR128 deckt die Nächte
   von April bis September bereits, im Winter fehlt der Überschuss.
2. **Garagen-PV ist das bessere Projekt.** ≈ 2,4 kWp O/W 10° bringen ≈ 2.170 kWh/a. Ohne Speicher ist das
   allerdings fast nur Einspeisung (kleiner, aber positiver Wert). Die günstigste Umsetzung ist ein einfacher
   Netz-Wechselrichter. Im 48-V-System nur dann, wenn der Speicher ohnehin kommt.
3. **Wenn der Speicher trotzdem kommt** (Notstrom über MP-II-AC-out, Autarkie, Hobby, später Wärmepumpe oder
   E-Auto nachts): **16S × 2 Packs, 32 Zellen, 2 × JK Inverter-BMS, Victron MultiPlus-II 48/5000 (auf 4,6 kVA
   begrenzt) + Cerbo GX + SmartSolar 150/35, Garagen-PV 3S2P**, Steuerung wie in `steuerung.md`. Dabei
   **Sungrow zuerst entladen** lassen (gleicher Netzbezug, weniger Wandlungsverluste). Der Na-Speicher dient
   dann als Reserve für die Übergangszeit und als Notstrom. Victron ist dem Deye LV vorzuziehen: Das
   Spannungsfenster passt zu 16S, die externe Steuerung (Mode 3) ist dokumentiert, und es entsteht kein zweiter
   Netzpunkt-Regler mit eigenem CT.
4. **K.-o.-Kriterien vor dem Zellkauf:** Zelldatenblatt (Spannungsgrenzen, Lade-Temperatur, Ströme) und
   Na-Ionen-Tauglichkeit des JK-BMS (Fragen A2/A3). Ohne beides ist die Auslegung in Punkt 1 nicht belastbar.
