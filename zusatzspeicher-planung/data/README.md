# Eingangsdaten

## `pvgis/` – PV-Erträge (belegt)
Stündliche Leistung für 1 kWp, PVGIS 5.3, Datenbank SARAH3, Jahre 2019–2023, Systemverluste 14 %,
Standort 51,365 N / 12,265 E. Abgerufen am 2026-12-14 mit `python -m calc.pvgis_download`.
Spalten: `time` (UTC, Minute :10), `P` [W], `G(i)` [W/m²], `H_sun` [°], `T2m` [°C], `WS10m`, `Int`.

| Datei | Neigung | Azimut (Kompass) | Zweck |
|---|---|---|---|
| hauptdach_ost / _west | 31° | 80° / 260° | Bestand |
| garage_flach | 0° | – | Variante flach |
| garage_ow10_ost / _west | 10° | 80° / 260° | Variante O/W 10° |
| garage_ow15_ost / _west | 15° | 80° / 260° | Variante O/W 15° |
| garage_sued15 | 15° | 180° | Platzhalter Balkon-PV |

PVGIS enthält **keine** Nahverschattung (Attika, Bäume, Nachbargebäude) und keine Verschmutzung/Schneebedeckung.

## Lastprofil aus Home Assistant
1. In HA: *Verlauf* → Entity des Hausverbrauchs wählen (Leistung in W **oder** Energiezähler in kWh) →
   Zeitraum möglichst 12 Monate → „Daten herunterladen“ (CSV: `entity_id,state,last_changed`).
   Für > 10 Tage hält der Recorder oft keine Rohdaten. Alternativ über die Langzeitstatistik
   (z. B. SQL-Abfrage auf `statistics`, Stundenwerte), dann in dasselbe CSV-Format bringen.
2. Datei als `data/lastprofil_ha.csv` speichern (nicht einchecken, falls privat – steht in `.gitignore`).
3. In `calc/config.yaml`: `last.quelle: ha`, `last.ha_entity: sensor.<deine_entity>`.
4. `python -m calc.run_all`

Wichtig: Gemeint ist der **Hausverbrauch** (alles, was im Haus verbraucht wird), nicht der Netzbezug.
Ohne passenden Sensor: `Netz + Sungrow-AC + Balkon` (vgl. `sensor.zs_hauslast_w`).
Gemessene Profile aus einem anderen Zeitraum werden über Mittelwerte je (Monat, Werktag/Wochenende, Stunde)
auf die PVGIS-Jahre gelegt (`lastprofil.auf_jahr_abbilden`).
