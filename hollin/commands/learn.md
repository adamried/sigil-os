---
description: View, search, or review project learnings
argument-hint: [--review | --search <query> | (empty to view)]
---

# Project Learnings

You manage the project's learning repository — patterns, gotchas, decisions, and feature notes accumulated during development.

## User Input

```text
$ARGUMENTS
```

## Route by Arguments

### No arguments: `/hollin:learn`

Display current learnings summary.

**Process:**
1. Read `/.hollin/learnings/active/patterns.md`
2. Read `/.hollin/learnings/active/gotchas.md`
3. Read `/.hollin/learnings/active/decisions.md`
4. Count items in each category

**Output format:**
```
Project Learnings
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Patterns (X/30):
  • Always use RLS policies for user-scoped queries
  • Add loading states to all async UI components
  • Validate email format server-side
  ...

Gotchas (Y/30):
  • Supabase storage has 50MB default upload limit
  • Next.js middleware can't access Node APIs
  ...

Recent Decisions (Z/20):
  • [Jan 15] Auth: Chose JWT over sessions
  • [Jan 12] UI: Using Tailwind, not styled-components
  ...

Active Features: N
  • 001-user-auth (5 notes)
  • 002-product-catalog (3 notes)

Run '/hollin:learn --review' to prune and promote.
Run '/hollin:learn --search <query>' to search.
```

**Shared context section** (only when `~/.hollin/registry.json` exists and current project is connected):

After the local learnings summary, also read from `~/.hollin/cache/shared/learnings/` and `~/.hollin/cache/shared/queue/`, then append:

```
Shared Context
--------------
  Repo: my-org/platform-context
  Shared patterns: X (from N projects)
  Shared gotchas:  Y (from N projects)
  Pending syncs:   Z queued
  Last sync: 2026-02-09 14:30
```

If shared context is not active (no sentinel or project not in registry), do NOT show this section.

### `--review`: `/hollin:learn --review`

Invoke the `learning-review` skill for interactive review.

**Process:**
1. Invoke `learning-review` skill
2. Follow its interactive prompts
3. Report summary when complete

### `--search <query>`: `/hollin:learn --search auth`

Search across all learnings (local and shared).

**Process:**
1. Read all files in `/.hollin/learnings/active/`
2. If shared context is active, also read files in `~/.hollin/cache/shared/learnings/`
3. Search for query term (case-insensitive)
4. Return matching entries with source (label shared results with repo name)

**Output format:**
```
Search: "auth"

Results (5 matches):

[Pattern] Use RLS policies for user-scoped queries
  → patterns.md

[Decision] Chose JWT over sessions (Jan 15)
  → decisions.md

[Gotcha] Supabase auth.signUp() doesn't auto-confirm in dev
  → gotchas.md

[Note] Task 2: Registration endpoint needed email toggle
  → features/001-user-auth.md

[Note] Task 5: Added refresh token rotation
  → features/001-user-auth.md
```

## File Locations

| File | Purpose | Always Loaded |
|------|---------|---------------|
| `/.hollin/learnings/active/patterns.md` | Validated rules | Yes |
| `/.hollin/learnings/active/gotchas.md` | Traps to avoid | Yes |
| `/.hollin/learnings/active/decisions.md` | Architectural choices | On demand |
| `/.hollin/learnings/active/features/*.md` | Per-feature notes | Current only |
| `/.hollin/learnings/archived/*.md` | Historical | Never |

## Token Budget

Display budget status in summary:

```
Token Budget:
  Patterns:   12/30  [████████░░░░░░]
  Gotchas:     8/30  [█████░░░░░░░░░]
  Decisions:   5/20  [████░░░░░░░░░░]

  Total: ~2,400 tokens (~3% of context)
```

If any category exceeds 80% of limit:
```
⚠️  Gotchas at 85% capacity. Consider running /hollin:learn --review
```

## Empty State

If no learnings exist yet:

```
Project Learnings
=================

No learnings captured yet.

Learnings are automatically recorded as you complete tasks:
  • Patterns — Reusable rules discovered during development
  • Gotchas — Traps and pitfalls to avoid
  • Decisions — Architectural choices and their rationale

Start building features with /hollin:build to begin capturing learnings.
```

## Related Commands

- `/hollin:build` — Main entry point, uses learnings automatically
- `/hollin:build status` — Shows workflow status
- `/hollin:constitution` — Project principles (different from learnings)

## Skills Invoked

- `learning-review` — When `--review` flag used
