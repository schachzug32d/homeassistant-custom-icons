# Home-Assistant-Entwürfe (ungetestet)

| Datei | Inhalt |
|---|---|
| `packages/zs_victron_modbus.yaml` | Modbus-TCP zum Cerbo GX: SoC, Batterie, AC-Leistung, ESS-Sollwert, BMS-Temperatur |
| `packages/zs_steuerung.yaml` | Quell-Mapping (Sungrow-Entities), Hauslast/Überschuss, Zustandsautomat, Sollwert-Schreiber mit Rampe und Totband, Fail-Safe |
| `packages/zs_frostschutz.yaml` | Überwachung der Boxtemperatur, optional Heizungsschaltung (2. Ebene) |

Einbinden: `configuration.yaml` → `homeassistant: packages: !include_dir_named packages`, Dateien nach
`/config/packages/` kopieren.

**Vor dem Aktivieren:** Im Abschnitt „Quell-Mapping“ in `zs_steuerung.yaml` die eigenen Sungrow-Entities und
**Vorzeichen** eintragen, Registerliste und Unit-IDs prüfen, `input_boolean.zs_freigabe` AUS lassen und den
Ablauf in `docs/steuerung.md` §5 befolgen. Konzept und Zustandsdiagramm: `docs/steuerung.md`.
