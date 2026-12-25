# Offene Punkte

Derzeit keine.

## Erledigt

### `custom-icons.js` war ungültiges JavaScript (behoben 2026-12-25)

Seit `95b252a` standen echte Zeilenumbrüche im Pfad, seit `43f1856` fehlten die Kommas in der viewBox. Ursache waren Handänderungen an der generierten Datei.

Behoben durch Umbenennen des SVG in `star-trek-figure.svg` und einen neuen Lauf von `svg-to-js.py`. Der Icon-Name bleibt `custom:star-trek-figure`. Geprüft mit `node --check` und im Browser gegen das Original-SVG, nicht in Home Assistant selbst.

**Merksatz:** `custom-icons.js` nie von Hand ändern, siehe [SVG-Konverter](svg-konverter.md).
