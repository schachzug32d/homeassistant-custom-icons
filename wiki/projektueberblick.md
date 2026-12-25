# Projektüberblick

Eigenes Icon-Set für Home Assistant, abgeleitet von `mathoudebine/homeassistant-custom-icons`. Lizenz: CC BY-NC-SA 4.0 (`README.md`).

## Ablauf

1. SVG in `icon-svg/` legen. Der Dateiname ohne Endung wird der Icon-Name.
2. `python3 svg-to-js.py` im Projektordner ausführen ([Details](svg-konverter.md)).
3. `custom-icons.js` über HACS (öffentliches Repo) oder von Hand nach `<config>/www/` bringen und als `extra_module_url` eintragen.
4. Home Assistant neu starten, Browser hart neu laden. Nutzung als `custom:<name>`.

## Dateien

| Datei | Zweck |
|---|---|
| `icon-svg/` | Quell-SVGs, derzeit nur `star-trek-svgrepo-com.svg` |
| `icon-svg/converted/` | Kontroll-SVGs des Konverters, nicht versioniert |
| `svg-to-js.py` | Konverter |
| `custom-icons.js` | Generierte Datei, die Home Assistant lädt; siehe [Offene Punkte](offene-punkte.md) |
| `hacs.json` | HACS-Metadaten (Name „My Custom Icons“) |
| `.github/workflows/validate.yaml` | HACS-Validierung bei Push und Pull Request |
