# Steuerkonzept: Sungrow ↔ Victron am selben Netzpunkt

## 1. Problem

Zwei Speichersysteme hinter **einem** Netzzähler (Sungrow iHomeManager). Wenn beide auf „Netz = 0 W“ regeln
(Sungrow über iHomeManager, Victron über einen eigenen ESS-Zähler), sehen beide denselben Fehler und reagieren
gleichzeitig. Folgen: Schwingen, gegenseitiges Umladen (Batterie A → Batterie B, doppelte Verluste) und
zufällige Lastaufteilung.

## 2. Lösung: ein Regler, ein gesteuertes Gerät

| Rolle | Gerät | Regelgröße | Takt |
|---|---|---|---|
| **Regler am Netzpunkt** | Sungrow SH10RT (unverändert, Eigenverbrauchsmodus) | Netzleistung (iHomeManager) | schnell (Sekunden) |
| **Gesteuert (Vorsteuerung)** | Victron MultiPlus-II in **ESS Mode 3 „External Control“**, **ohne** eigenen Netzzähler | Sollwert aus HA | langsam (10 s, Rampe, Totband) |
| Fail-Safe-Instanz | Node-RED auf dem Cerbo GX + VE.Bus-Watchdog | Heartbeat von HA | 30 s |

- Am Sungrow wird **nichts** geschrieben (Garantie, kein Eingriff in die Netzregelung).
- Der Victron-Sollwert wird aus der **Hauslast** berechnet (`Netz + Sungrow-AC + Victron-AC + Balkon`). Die
  Hauslast ändert sich nicht, wenn sich die Aufteilung zwischen Sungrow und Victron ändert. Deshalb koppelt der
  Victron-Sollwert nicht auf die Sungrow-Regelung zurück.
- Victron bekommt `Last − Marge` (z. B. 100 W). Den Rest und alle schnellen Lastsprünge übernimmt der Sungrow.
  Der Sungrow ist damit „zweite Priorität beim Entladen“, ohne dass man ihn umkonfigurieren muss.

### Prioritäten

| Situation | Reihenfolge | Wie umgesetzt |
|---|---|---|
| PV-Überschuss | 1. Sungrow-Speicher, 2. Victron-Speicher, 3. Netz | Der Sungrow speist erst ein, wenn sein Speicher voll ist oder er an seiner Ladeleistungsgrenze liegt. Victron lädt nur aus **echter Einspeisung**. Lädt Victron zu viel, entlädt der Sungrow. Das erkennt `zs_ueberschuss_w` am Term `min(0, P_Sungrow-Bat)` und regelt den Victron-Ladesollwert sofort zurück. Optional: Mindest-SoC des Sungrow (`zs_sg_soc_vorrang`). |
| Garagen-PV (DC) | lädt immer direkt den Victron-Speicher | MPPT am Victron-DC-Bus. Bei Sollwert 0 geht die Garagen-PV in die Batterie. Ist die voll, regelt der MPPT ab. |
| Defizit / Nacht | 1. Victron, 2. Sungrow, 3. Netz | Victron-Sollwert = Hauslast − Marge, bis SoC_min erreicht ist |
| Variante „Sungrow zuerst“ | 1. Sungrow, 2. Victron | `input_number.zs_sg_soc_entladefreigabe` z. B. 10 %: Victron entlädt erst, wenn der Sungrow fast leer ist. Laut Simulation gleicher Netzbezug bei deutlich weniger Wandlungsverlusten (siehe `ergebnisse.md` §3) → **Empfehlung**; Default bleibt 100 % (= Vorgabe Victron zuerst) |
| E-Auto (ID.4, AC22E) | Die Wallbox ist Teil der Hauslast. Ob der Victron das Auto mitversorgt, schaltet `input_boolean.zs_speicher_ins_auto` (Default EIN). | Ist es AUS, wird `sensor.zs_wallbox_w` aus dem Entlade-Sollwert herausgerechnet. Der Victron schafft höchstens 4,6 kW, bei 11 kW Ladeleistung deckt der Sungrow bzw. das Netz den Rest. PV-Überschussladen bleibt Sache der Sungrow/AC22E-Logik. Laut Simulation ist der entscheidende Hebel, dass der **Sungrow-Speicher** ins Auto entladen darf (`ergebnisse.md`, E-Auto-Tabelle, Fall A vs. C) |
| Netzladen | nie | kein Zustand mit positivem Netzbezug für den Victron. Ladesollwert ≤ Überschuss (EEG, siehe formales.md) |

## 3. Zustandsautomat

```mermaid
stateDiagram-v2
    [*] --> AUS
    AUS --> LEERLAUF: Freigabe EIN
    LEERLAUF --> LADEN: Überschuss > 300 W für 2 min<br/>und SoC_V < 98 %<br/>und T_BMS ≥ 2 °C
    LADEN --> LEERLAUF: Überschuss-Bedingung 3 min weg
    LEERLAUF --> ENTLADEN: Defizit > 200 W für 1 min<br/>und Reserve AUS
    ENTLADEN --> LEERLAUF: Defizit 2 min weg
    ENTLADEN --> RESERVE: SoC_V ≤ SoC_min (10 %)
    RESERVE --> ENTLADEN: SoC_V ≥ SoC_min + 5 %
    RESERVE --> LADEN: Überschuss
    LADEN --> ENTLADEN: (über LEERLAUF, Laden hat Vorrang)
    state "FAILSAFE (Sollwert 0)" as FAILSAFE
    LEERLAUF --> FAILSAFE: Daten > 90 s alt / VE.Bus-Fehler / BMS-Alarm / ESS ≠ Mode 3
    LADEN --> FAILSAFE
    ENTLADEN --> FAILSAFE
    RESERVE --> FAILSAFE
    FAILSAFE --> LEERLAUF: alles wieder OK
    LEERLAUF --> AUS: Freigabe AUS
```

Sollwert je Zustand (Paket-Konvention: + = Victron gibt ins Haus ab, − = Victron lädt):

| Zustand | Sollwert |
|---|---|
| AUS, FAILSAFE, LEERLAUF, RESERVE | 0 W (Garagen-PV lädt weiter DC) |
| LADEN | −min(P_Lade_max, Überschuss_gefiltert − Marge) |
| ENTLADEN | +min(P_Entlade_max ≤ 4,6 kVA, Hauslast_gefiltert − Marge) |

### Hysterese / Stabilität

| Mechanismus | Wert (Default) | Wo |
|---|---|---|
| Zeitliche Hysterese Laden | ein 2 min / aus 3 min | `binary_sensor.zs_bedingung_laden` (`delay_on/off`) |
| Zeitliche Hysterese Entladen | ein 1 min / aus 2 min | `binary_sensor.zs_bedingung_entladen` |
| SoC-Hysterese | Sperre ≤ 10 %, Freigabe ≥ 15 % | `input_boolean.zs_reserve_aktiv` |
| Tiefpass | 30 s (Last), 60 s (Überschuss) | `sensor.zs_*_lp` (filter-Plattform) |
| Rampe | 500 W je 10 s | Automation `zs_sollwert_schreiber` |
| Totband | 50 W | dito |
| Marge | 100 W | Rest übernimmt der Sungrow |

## 4. Fail-Safe (Ziel: bei jedem Fehler → Victron 0 W, Sungrow arbeitet wie heute)

1. **HA-seitig:** Zustand FAILSAFE, wenn Messwerte älter als 90 s oder nicht verfügbar sind, bei VE.Bus-Fehler,
   BMS-Alarm oder Hub4Mode ≠ 3. Beim Stoppen und Starten von HA wird sofort 0 W geschrieben.
2. **VE.Bus-Watchdog (Mode 3):** Laut Victron-Doku zu ESS Mode 3 fällt der Multi auf 0 W/Passthru zurück, wenn der
   Sollwert eine Zeit lang nicht neu geschrieben wird (in Erinnerung ≈ 60 s → **verifizieren**). Der Schreiber in
   HA schreibt deshalb mindestens alle 30 s, auch bei unverändertem Wert.
3. **Node-RED auf dem Cerbo (Venus OS Large):** unabhängig von HA. Alle 30 s wird
   `GET http://<HA>:8123/api/states/input_datetime.zs_heartbeat` (Long-Lived-Token) abgefragt. Ist der Zeitstempel
   älter als 90 s oder schlägt die Abfrage fehl, schreibt Node-RED `/Hub4/L1/AcPowerSetpoint = 0` über den
   Victron-Node und wiederholt das. Das deckt auch den Fall ab, dass HA „hängt“, aber nicht stoppt.
   ```
   [inject 30s] → [http request HA] → [function: alt = now - ts > 90s || err] → [switch alt?]
                                                          └─ ja → [victron-output-ess: AcPowerSetpoint L1 = 0]
   ```
4. **Hardware:** Das BMS begrenzt Laden und Entladen über CAN (CVL/CCL/DCL, DVCC im GX). Der Victron schaltet bei
   Unterspannung ab. Die Box-Heizung hat einen eigenen Thermostat (siehe `ha/packages/zs_frostschutz.yaml`).

Ohne Victron-Sollwert arbeitet der Bestand exakt wie heute. Der Fail-Safe ist damit „Bestand“ und nie ein
undefinierter Zustand.

## 5. Inbetriebnahme-Schritte (Vorschlag)

1. VEConfigure: ESS-Assistent, Ländereinstellung/Grid Code **VDE-AR-N 4105**, Wechselrichterleistung auf
   **≤ 4,6 kVA** begrenzen, Ladestrom so begrenzen, dass die AC-Bezugsleistung **≤ 4,2 kW** bleibt
   (§14a, siehe formales.md).
2. GX: DVCC an, BMS (JK über CAN, Pylontech-Protokoll) als Batteriemonitor, Modbus-TCP an, ESS-Modus
   „External Control“ (Hub4Mode = 3).
3. HA: Pakete einbinden, `zs_freigabe` AUS lassen und alle Sensoren (Vorzeichen!) gegen die App-Werte prüfen.
4. Sollwert von Hand testen (`script.zs_victron_schreiben`, ±500 W). Dabei Netz, Sungrow und Victron beobachten.
5. Fail-Safe testen: HA stoppen, Netzwerkkabel am Cerbo ziehen, Modbus-Integration deaktivieren. Jedes Mal muss der
   Victron innerhalb der Watchdog-Zeit auf 0 W gehen.
6. Erst danach `zs_freigabe` EIN. Die ersten Wochen mit Logbuch und Verlauf beobachten.

## 6. Offene Punkte dazu

Siehe `offene_fragen.md`, Abschnitt „Steuerung“: Registeradressen und Unit-IDs, Vorzeichen von Register 37, Dauer
des Mode-3-Watchdogs, Vorzeichen der Sungrow-Sensoren und deren Abfragezyklus, ob ESS Mode 3 ohne Netzzähler
zulässig ist.
