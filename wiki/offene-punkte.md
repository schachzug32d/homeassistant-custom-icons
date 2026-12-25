# Offene Punkte

## `custom-icons.js` ist ungültiges JavaScript

Stand 2026-12-25, Commit `43f1856`. `node --check` meldet „Unexpected number“ in Zeile 2, Home Assistant kann die Datei so nicht laden.

- Die viewBox steht als `0 0 219.667 219.667` ohne Kommas (seit `43f1856`).
- Der Pfad enthält echte Zeilenumbrüche innerhalb der Zeichenkette (seit `95b252a`).

**Lösung:** `python3 svg-to-js.py` neu ausführen. In einer Kopie getestet: Das Ergebnis besteht `node --check`.

**Vorher entscheiden:** In der Datei heißt das Icon `star-trek-figure`, das SVG aber `star-trek-svgrepo-com.svg`. Ohne Umbenennung des SVG hieße es nach dem Lauf `custom:star-trek-svgrepo-com`.

Siehe [SVG-Konverter](svg-konverter.md).
