# Move from the Claude edition to Codex

The two editions can coexist in one project. Installing the Codex edition does
not remove Claude's `CLAUDE.md`, root `HOLLIN.md`, plugin manifest, commands, or
hooks. Codex setup reuses existing `.hollin/` work and proposes missing files
instead of overwriting it.

## Invocation map

Codex public skills use the plugin namespace shown below. Plain-language
requests work too.

| Claude command | Codex invocation | Codex owner |
|---|---|---|
| `/hollin:build` | `$hollin:build` | Public build skill |
| `/hollin:setup` | `$hollin:setup` | Public setup skill |
| `/hollin:config` | `$hollin:config` | Public config skill |
| `/hollin:spec` | `$hollin:spec` | Public spec skill |
| `/hollin:review` | `$hollin:review` | Public review skill |
| `/hollin:export` | `$hollin:export` | Public export skill |
| `/hollin:learn` | `$hollin:learn` | Public learn skill |
| `/hollin:update` | `$hollin:update` | Public update skill |
| `/hollin:continue` | `$hollin:build continue` | Build mode |
| `/hollin:dashboard` | `$hollin:build dashboard` | Build mode |
| `/hollin:status` | `$hollin:build status` | Build mode |
| `/hollin:tasks` | `$hollin:build tasks` | Build mode and pipeline stage |
| `/hollin:constitution` | `$hollin:setup constitution` | Setup/config mode |
| `/hollin:profile` | `$hollin:setup profile` | Setup/config mode |
| `/hollin:connect` | `$hollin:config connect` | Config integration mode |
| `/hollin:audit` | `$hollin:build audit` | Build/config mode |
| `/hollin:handoff` | `$hollin:export handoff` | Internal export procedure |
| `/hollin:design` | `$hollin:build design` | Internal design procedure |

## Behavioral differences in the preview

- Codex automatic commits default to off.
- Hooks are optional advice; the skills own all required checks.
- Optional Codex agents are generated per project after confirmation.
- The Codex preview uses project settings by default. Reading or writing
  `~/.hollin` requires project opt-in and a separate permission.
- Shared GitHub context uses an explicit `gh` adapter and one safe offline queue.

## Existing-project verification

Run `$hollin:setup`. Its plan identifies migration/verification mode. Check the
proposed changes, especially any legacy `/memory/waivers.md` move or state
format migration. State migration offers a dry-run diff and creates a backup.
Waivers remain tracked; setup never silently changes their Git status.

Historical prose is left alone. Only active instructions and templates are
corrected when an old absolute-looking Hollin path would change behavior.
