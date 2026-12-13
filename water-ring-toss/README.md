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
