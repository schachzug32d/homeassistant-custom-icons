# Claude-Skills

Skills für Claude Code liegen als Kopie in `.claude/`, weil `/plugin` in der Cloud nicht verfügbar ist. Mit den Icons haben sie nichts zu tun ([Projektüberblick](projektueberblick.md)).

| Quelle | Stand | Übernommen | Lizenz |
|---|---|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) | `688f28b` (2026-12-23) | `skills/engineering`, `skills/productivity`: 27 Skills | MIT, `.claude/licenses/mattpocock-skills-LICENSE` |
| [cursor/plugins](https://github.com/cursor/plugins), `harness/pstack/claude-code` | `3f7f415` (2026-12-24) | 58 von 60 Skills, 2 Agents, Docs | MIT, `.claude/licenses/cursor-pstack-LICENSE` |

## Entscheidungen

- Bei gleichem Namen gilt die Version von Matt Pocock (Vorgabe des Nutzers, 2026-12-25). Betroffen: `tdd` und `teach`. pstack-Texte, die `/tdd` oder `/teach` nennen, landen daher bei Pococks Skills, die anders arbeiten.
- Kein Präfix `pstack:`, Aufruf direkt als `/poteto-mode` usw.

## Gegenüber dem Original geändert

Nur Verweise, in `.claude/docs/harness/claude-code.md`, `.claude/docs/guide/01-setup.md`, `.claude/skills/poteto-help/SKILL.md` und `.claude/agents/poteto-agent.md`. Bei einem Update dort erneut anpassen. `CLAUDE_PLUGIN_ROOT` kam im Original nicht vor.
