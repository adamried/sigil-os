# Setup behavior

Fresh setup creates only files declared in `state-files.json`. Existing setup
enters verification mode and proposes additions without replacing committed
project artifacts.

The durable `AGENTS.md` block is:

```text
<!-- HOLLIN-CODEX-START v1 -->
When a request uses Hollin, read `.hollin/HOLLIN.md` before acting.
Use the installed Hollin public skill that matches the requested outcome.
Hollin workflow pacing never changes Codex permissions or managed policy.
<!-- HOLLIN-CODEX-END -->
```

The helper treats marker `v1` as a checked format. Duplicate, unbalanced, or
unknown-version markers are conflicts, not repair opportunities.

The detailed neutral rules live in `.hollin/HOLLIN.md`. Setup completion always
requires a new session before those durable instructions are assumed active.
