# SVG-Konverter

Quelle: `svg-to-js.py`. Gehört zum [Projektüberblick](projektueberblick.md).

## Verhalten

- Liest alle Dateien direkt in `icon-svg/` (außer `.DS_Store`) und überschreibt `custom-icons.js` vollständig. Handänderungen gehen dabei verloren.
- Unterstützt `path`, `circle`, `ellipse`, `polygon`, `polyline`, `rect`, auch innerhalb von `g`. Findet er dort andere Elemente, überspringt er das Icon mit der Meldung „Incompatible icon“.
- Alle Formen werden zu einem einzigen Pfad verkettet, nach Elementtyp und nicht nach Reihenfolge im SVG. Das Aussehen kann daher abweichen.
- Ignoriert Farben, Stile und Transformationen. Runde Ecken bei `rect` fehlen (TODO im Code).

## Ausgabeformat

`"name":[x,y,breite,hoehe,"pfad"],` mit Kommas in der viewBox und dem Pfad in einer Zeile. Leerzeichen statt Kommas oder echte Zeilenumbrüche im Pfad sind ungültiges JavaScript.

## Prüfen

`node --check custom-icons.js` findet Syntaxfehler.
