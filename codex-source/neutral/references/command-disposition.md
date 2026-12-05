# Claude-command to Codex-skill disposition

| Claude command | Codex owner |
|---|---|
| `build` | public `build` skill |
| `setup` | public `setup` skill |
| `config` | public `config` skill |
| `spec` | public `spec` skill |
| `review` | public `review` skill |
| `export` | public `export` skill |
| `learn` | public `learn` skill |
| `update` | public `update` skill |
| `continue` | `build` continue mode |
| `dashboard` | `build` dashboard mode |
| `status` | `build` status mode |
| `tasks` | `build` tasks mode and pipeline phase |
| `constitution` | `setup` or `config` constitution mode |
| `profile` | `setup` or `config` profile mode |
| `connect` | `setup` or `config` integration mode |
| `audit` | `build` or `config` audit mode |
| `handoff` | internal export procedure |
| `design` | internal build design procedure |

Each row has exactly one canonical owner. A future thin alias may route to the
owner but may not duplicate workflow logic.
