# Wasserringe (Water Ring Toss)

Ein Wasserringspiel als einzelne, eigenständige `index.html` (HTML + CSS + JavaScript, keine externen Abhängigkeiten), optimiert für iPhone 15 / Safari im Hochformat.

## Spielen
- `index.html` in Safari öffnen (über einen beliebigen Webserver oder GitHub Pages).
- „Teilen → Zum Home-Bildschirm“ startet das Spiel im Vollbild.
- Linker/rechter Knopf (auch beide gleichzeitig): Wasserstoß aus der jeweiligen Düse. Kurz tippen = kleiner Stoß, gedrückt halten = stärker (bis zum Maximum).
- Am Desktop: Pfeiltasten ←/→ (oder A/L), Esc = Pause.

## Debug-Modus
`index.html?debug=1` – alle Level frei, FPS-Anzeige, Kollisionsformen, Level vor/zurück, „Sieg“-Knopf.
`index.html?debug=1&level=23` springt direkt in Level 23.

## Code-Aufbau (im `<script>`)
1. **SIM** – Level-Tabelle (`LEVELS`) und 2D-Physik (120 Hz fester Zeitschritt), ohne DOM-Zugriff. Der Block zwischen `// ===== SIM START =====` und `// ===== SIM END =====` lässt sich in Node laden, z. B. für automatische Lösbarkeitstests.
2. **THEMES** – 10 Themenwelten × 5 Level.
3. **AUDIO** – Web-Audio-Synthese (startet erst nach dem ersten Tippen).
4. **RENDER** – Canvas: Gehäuse und Hintergrund gecacht, dynamische Partikel, Ringe, Stäbe.
5. **INPUT** – Pointer Events (Multitouch), Tastatur, Neigung (DeviceOrientation, nur nach Einschalten im Menü).
6. **UI/GAME** – Menüs, Fortschritt (localStorage), Spielschleife, Pause bei `visibilitychange`.

## Physik in Kürze
- Ringe sind starre Körper (Position, Winkel, Geschwindigkeit, Drehgeschwindigkeit); von der Seite gesehen eine Kapsel mit zwei „Schläuchen“.
- Wasser wirkt an 5 Punkten entlang des Rings, mit anisotropem Widerstand (Breitseite stärker als Kante) → Flattern, Gleiten, Drehen.
- Wasserstöße sind Pakete („Blobs“), die sich kegelförmig ausbreiten und abbremsen; dazu Ansaugung an der laufenden Düse und eine träge Rückströmung (oben zur Mitte, in der Mitte abwärts).
- Auffädeln nur, wenn die Stabspitze im Ringloch liegt, der Ring nach unten sinkt und der Kippwinkel innerhalb der Level-Toleranz liegt (und die Farbe passt).
- Stäbe hängen an der Rückwand etwas über dem Boden, damit lose Ringe immer zu einer Düse zurückrutschen (keine toten Ecken).

## Lösbarkeit / Schwierigkeit
Alle 50 Level wurden headless (Node, mit dem SIM-Block) von einem ungezielten Zufallsspieler gelöst
(drückt die Düse unter einem losen Ring, zufällige Haltedauer 0,4–2,2 s). Dessen Median an Wasserstößen
diente als Schwierigkeitsmaß, um die Reihenfolge zu glätten und die Sterngrenzen festzulegen
(3★ ≈ 0,65 × Median, 2★ ≈ 1,3 × Median; Farblevel × 0,75, da der Zufallsspieler Farben ignoriert).
