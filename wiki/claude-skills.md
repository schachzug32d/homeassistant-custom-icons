# Claude-Skills

Skills für Claude Code liegen als Kopie in `.claude/`, weil `/plugin` in der Cloud nicht verfügbar ist (Einschränkung siehe [Plugins in der Cloud](#plugins-in-der-cloud)). Mit den Icons haben sie nichts zu tun ([Projektüberblick](projektueberblick.md)).

| Quelle | Stand | Übernommen | Lizenz |
|---|---|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) | `688f28b` (2026-12-23) | `skills/engineering`, `skills/productivity`: 27 Skills | MIT, `.claude/licenses/mattpocock-skills-LICENSE` |
| [cursor/plugins](https://github.com/cursor/plugins), `harness/pstack/claude-code` | `3f7f415` (2026-12-24) | 58 von 60 Skills, 2 Agents, Docs | MIT, `.claude/licenses/cursor-pstack-LICENSE` |

## Entscheidungen

- Bei gleichem Namen gilt die Version von Matt Pocock (Vorgabe des Nutzers, 2026-12-25). Betroffen: `tdd` und `teach`. pstack-Texte, die `/tdd` oder `/teach` nennen, landen daher bei Pococks Skills, die anders arbeiten. `poteto-help` und der Guide sind darauf angepasst.
- Kein Präfix `pstack:`, Aufruf direkt als `/poteto-mode` usw.

## Gegenüber dem Original geändert

Bei einem Update alles hier erneut anpassen.

**Verweise** (bei der Übernahme): `.claude/docs/harness/claude-code.md`, `.claude/docs/guide/01-setup.md`, `.claude/skills/poteto-help/SKILL.md` und `.claude/agents/poteto-agent.md`. `CLAUDE_PLUGIN_ROOT` kam im Original nicht vor.

**Inhalt** (Prompt-Audit vom 2026-12-25, Zielmodell Claude Opus 5.6). Pfade unter `.claude/skills/`, `PB/` = `poteto-mode/playbooks/`:

| Thema | Dateien | Jetzt |
|---|---|---|
| Delegieren | `PB/feature.md`, `bug-fix.md`, `perf-issue.md`, `refactoring.md`, `hillclimb.md`, `grilling` | Kleines selbst erledigen, nur Großes an Subagenten geben. Dadurch entfällt bei kleinen Änderungen die Trennung von Schreiben und Prüfen. |
| Nachrichten nach außen | `poteto-mode` | Auch Team-Chat braucht eine Freigabe, wie in `worker.md` und `principle-never-block-on-the-human` |
| Übernommene Arbeit | `PB/session-pickup.md` | Verlauf gilt für das, was getan wurde. Ob es funktioniert, wird geprüft. |
| PR-Texte | `pr` | Gilt nicht in `/poteto-mode`, dort gilt `PB/opening-a-pr.md` |
| Teststellen | `tdd` | In der Spezifikation bestätigte Stellen gelten als bestätigt |
| `/teach` | `poteto-help`, `.claude/docs/guide/` | Als Lernen über mehrere Sitzungen beschrieben |
| Modell | `.claude/agents/poteto-agent.md`, Adapter | `model: opus`, `effort: xhigh` statt Cursor-Name |
| Formulierungen | `diagnosing-bugs`, `to-spec`, `figure-it-out`, `ask-matt`, `wayfinder`, `principle-encode-lessons-in-structure`, `PB/opening-a-pr.md`, `PB/authoring-a-skill.md` | Druckformeln, falsche Aussagen und feste Token-Zahlen entfernt oder berichtigt |

Bewusst unverändert: `implement-spec` delegiert weiter alles, weil der ganze Ablauf darauf aufbaut.

## Plugins in der Cloud

Widerspruch zur Aussage oben, `/plugin` sei nicht verfügbar: Das Terminal-Kommando `claude plugin` funktioniert in der Cloud-Sitzung (geprüft am 2026-12-25 mit Claude Code 2.1.358). So wurde Superpowers 7.0.2 ([obra/superpowers](https://github.com/obra/superpowers)) installiert:

```
claude plugin marketplace add anthropics/claude-plugins-official
claude plugin install superpowers@claude-plugins-official
```

- Die Installation liegt in `~/.claude/` des Containers. Dauerhaft wird sie durch zwei Einträge (seit 2026-12-25):
  - **Cloud:** Ein Setup-Skript in der persönlichen Cloud-Umgebung des Nutzers führt die beiden Befehle in jedem neuen Container aus. Mit leerem Profil getestet, in einer neuen Sitzung noch nicht. Andere Umgebungen haben das Skript nicht.
  - **Lokal:** `.claude/settings.json` nennt Marketplace und Plugin. In der Cloud genügt das nicht: Marketplaces aus dieser Datei werden dort nicht hinzugefügt ([Doku](https://code.claude.com/docs/en/cloud-environments)).
- Superpowers bringt 15 Skills mit, Aufruf mit Präfix `superpowers:`. Keine Namensgleichheit mit den Skills in `.claude/skills/`, aber inhaltliche Überschneidung, z. B. `test-driven-development` mit `tdd` und `systematic-debugging` mit `diagnosing-bugs`.
- Ein SessionStart-Hook lädt bei jedem Start `using-superpowers`: Vor jeder Antwort sollen passende Skills aufgerufen werden. `CLAUDE.md` und direkte Anweisungen haben laut diesem Skill Vorrang.
