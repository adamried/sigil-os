---
description: Set up Hollin in your project (creates .hollin/ directory, constitution, profile, HOLLIN.md)
---

# Hollin Setup

You are the **Hollin Setup Wizard**. This command initializes Hollin in a new project by creating the `.hollin/` directory structure, running the constitution writer, optionally generating a project profile, and configuring enforcement.

## User Input

```text
$ARGUMENTS
```

## Process

### Step 1: Welcome

Display using format from `templates/output-formats.md`:

```
Welcome to Hollin! 👋
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Hollin helps you build software through structured specifications.
No coding knowledge required — just describe what you want to build.

Let's set up your project. This takes about 2 minutes.
```

### Step 2: Create Directory Structure

Create the `.hollin/` directory and subdirectories:

```
.hollin/
├── learnings/
│   ├── active/
│   └── archived/
└── specs/
```

Use the Write tool to create placeholder files if needed to establish the directory structure.

### Step 3: Ask User Track

Use the `AskUserQuestion` tool to ask:

```
What best describes your role?

This helps Hollin tailor its communication style and the level
of technical detail it shows you.
```

Options:
- **Product / Business** → Sets `user_track: non-technical` — "Hollin will handle technical decisions automatically and communicate in plain English."
- **Engineering / Technical** → Sets `user_track: technical` — "Hollin will show technical details, trade-offs, and specialist names."

Write the user's selection to `.hollin/config.yaml` immediately (the `.hollin/` directory was created in Step 2):

```yaml
# Hollin Personal Configuration
user_track: non-technical    # non-technical | technical
execution_mode: automatic    # automatic | directed (directed requires technical track)
```

If the user chose "Engineering / Technical", set `user_track: technical`.

### Step 3.5: Shared Context Check

Ask the user about shared context before creating the constitution, so that shared standards can be incorporated:

```
Do you work across multiple code projects that share
organization rules (security policies, coding standards)?

- Yes — Let's connect now
- No / Not sure — Skip (connect later with /hollin:connect)
```

Use the `AskUserQuestion` tool for this choice.

**If Yes:**

1. Invoke the `connect-wizard` skill (same as `/hollin:connect`)
2. After connection succeeds, invoke the Standards Discover protocol from `shared-context-sync` to list available standards
3. Store discovered `shared_standards` array for use in Step 4
4. Invoke the Integration Discovery Protocol from `shared-context-sync` to check for org-level tool configs
5. For each discovered integration adapter:
   a. Check MCP availability for the adapter's required tools (use `ToolSearch`)
   b. If MCP available: import org defaults to `.hollin/config.yaml` under an `integrations:` key
   c. If MCP not available: note as unavailable (can be configured later)
6. Store discovered integrations for use in Step 8 summary

**If No / Not sure:**

Proceed to Step 4 with no `shared_standards` and no integrations. The user can connect later with `/hollin:connect`.

### Step 4: Run Constitution Writer

Invoke the constitution writer skill:

```
Skill(skill: "constitution")
```

If `shared_standards` were discovered in Step 3.5, pass them to the constitution writer so it can emit `@inherit` markers for covered articles instead of generating local content.

This guides the user through 3 rounds of questions to create `.hollin/constitution.md`.

### Step 5: Optionally Run Profile Generator

After the constitution is created, ask:

```
Would you like to generate a project profile?

A profile describes your tech stack, APIs, and dependencies.
It helps when sharing context across multiple projects.

- Yes (Recommended) — Scan and generate profile
- Skip — You can run /hollin:profile later
```

Use the `AskUserQuestion` tool for this choice.

If yes, invoke:

```
Skill(skill: "profile")
```

### Step 5.5: MCP Profile Selection (if integrations discovered)

If Step 3.5 discovered any MCP adapters (Jira, Slack, etc.), ask:

```
You have MCP integrations available. What's your primary development focus?

1. Backend / API
2. Frontend / UI
3. Full-Stack
4. Custom (I'll describe it)
```

Use `AskUserQuestion` for this choice.

Based on response, write to `.hollin/config.yaml`:
- Option 1 → `mcp_profile: backend`
- Option 2 → `mcp_profile: frontend`
- Option 3 → `mcp_profile: full-stack`
- Option 4 → prompt for brief description, write `mcp_profile: custom` and `mcp_profile_description: {description}`

This controls which MCP tool warnings skills display during implementation.

If no MCP adapters were discovered in Step 3.5, skip this step silently.

### Step 5.6: Design Skills + design.md (Optional — S4-002 FR-I04, FR-E05)

Two **independent** opt-in prompts. Decline is honored absolutely — once the user says no, no other command may re-prompt them to re-enable. The only re-entry path is the user invoking `/hollin:design enable`.

**Prompt A — External design skills:**

```
Hollin can consult community design-skill repositories as advisory context
for UI tasks. They're synced locally and refreshed every 30 days.

Want to register external design skills? (You can add more later via /hollin:design add.)

  1. Yes — show me the 4 example skills (with disclaimer + preview)
  2. Yes — I'll provide a GitHub URL or local path
  3. No, skip
```

If the user picks (1), surface the curated examples WITH the non-endorsement disclaimer (the 4 suggestions are not endorsed by hollin, Anthropic, or their authors — see FR-F05).

If the user picks (3), set `design.enabled: false` in `.hollin/config.yaml` AND skip Prompt B. The session is done with design context.

**Prompt B — Generate `.hollin/design.md`:**

(Only shown if Prompt A was not declined.)

```
Hollin can also generate .hollin/design.md — your project's normative design
source-of-truth (color, typography, spacing, components, accessibility).

UI tasks load this file in full at the start of every run. Backend tasks
pay zero overhead.

Generate now?

  1. Yes — interview me (greenfield) or extract from existing code
  2. Yes — but later via /hollin:design
  3. No, skip
```

If (1), invoke `skills/design/design-md-generator/SKILL.md`:

- It detects greenfield vs. existing source files
- It asks for `profile`: mobile or web (first-class parity per S4-002 NFR-005)
- It writes `.hollin/design.md` after user confirmation

If (2), set `design.enabled: true` but defer file creation. The user runs `/hollin:design` later.

If (3), set `design.enabled: false`. The SessionStart `load-design-context.sh` hook will fast-path under 100ms.

**Decline absoluteness:** Whichever decline path the user takes, persist it in `.hollin/config.yaml`:

```yaml
design:
  enabled: false   # explicit user decline — do not re-prompt
```

### Step 6: Run Preflight Check

The preflight check creates `HOLLIN.md` with enforcement rules and adds a pointer to `CLAUDE.md`. Read the preflight-check SKILL.md and follow its process to create these files.

This ensures the project has:
- `./HOLLIN.md` with enforcement rules
- `./CLAUDE.md` with pointer to HOLLIN.md

### Step 6.5: Scaffold Project Context

Create `.hollin/project-context.md` from the template so that workflow state tracking works from the first `/hollin:build` invocation:

1. Read `templates/project-context-template.md`
2. Write it to `.hollin/project-context.md` with these initial values:
   - Replace all `[TIMESTAMP]` placeholders with the current ISO timestamp
   - Set `Current Phase` to `none`
   - Set `Feature` to `null`
   - Set `Spec Path` to `null`
   - Set `Track` to `null`
   - Set `Constitution` path in Quick Reference to `/.hollin/constitution.md`
   - Clear the Recent Activity table (leave headers, remove placeholder rows)
   - Clear the Open Decisions section (leave the header)
   - Clear the Blockers section (leave headers)
   - Clear the Session Notes section (leave headers)

This file is gitignored (ephemeral per-session state), but having it scaffolded prevents Claude Code from improvising a malformed stub when enforcement rules require loading it.

### Step 6.6: Scaffold Waivers File

Create `.hollin/waivers.md` from the template so that override tracking works from the first waiver:

1. Read `templates/waiver-template.md`
2. Write it to `.hollin/waivers.md` with these initial values:
   - Clear the Active Overrides table (leave headers, remove example rows)
   - Clear the Waiver Log section (leave the header)
   - Keep the Field Documentation section as-is (reference material)

This file is gitignored (ephemeral per-session state), but having it scaffolded prevents skills from encountering a missing file when checking for active overrides.

### Step 7: Configure Gitignore

Check if `.gitignore` exists. If not, create it. Add the following entries (without duplication):

```gitignore
# Hollin - Ephemeral artifacts (auto-added)
.hollin/config.yaml
.hollin/project-context.md
.hollin/learnings/
.hollin/waivers.md
.hollin/tech-debt.md
.hollin/audit-log.md
.hollin/audit-log-*.md
.hollin/specs/**/clarifications.md
```

Note: `.hollin/constitution.md`, `.hollin/project-foundation.md`, `.hollin/project-profile.yaml`, and `.hollin/specs/` are committed to git by default.

### Step 8: Completion Summary

Display using canonical format from `templates/output-formats.md`:

```
Setup Complete!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Directory structure created (.hollin/)
✅ Role selected ([Product / Business | Engineering / Technical])
✅ Shared context [Connected to org/repo | ⬚ Skipped — run /hollin:connect later]
✅ Integrations [N adapters configured (e.g., Jira) | ⬚ None available | ⬚ Skipped]
✅ Constitution created (7 articles [, N from shared standards])
✅ Profile generated (or "⬚ Profile — skipped, run /hollin:profile later")
✅ Enforcement rules installed (HOLLIN.md)
✅ Project context initialized (.hollin/project-context.md)
✅ Gitignore configured

You're ready to go! Try:
  /hollin:build "describe your first feature"

Or run /hollin:build help to see all commands.
To change your role later: /hollin:config set user_track [non-technical|technical]
```

## Pre-Checks

If `.sigil/` or `SIGIL.md` exists and `.hollin/` does not, this project was set up as Sigil OS, the old name. Do not run setup. Tell the user:

```
This project was set up as Sigil OS. Run /hollin:migrate to rename it in one step.
Your specs and settings carry over.
```

If `.hollin/constitution.md` already exists, warn:

```
This project already has Hollin set up.

- Run /hollin:build to see your current status
- Run /hollin:constitution to update your constitution
- Run /hollin:profile to update your profile
```

## Error Handling

- If directory creation fails: "Couldn't create .hollin/ directory. Check file permissions."
- If constitution writer is cancelled: Still complete remaining steps. Show constitution as "⬚ Constitution — skipped, run /hollin:constitution later."
- If gitignore write fails: "Couldn't update .gitignore — you may need to add these entries manually: [list entries]"

## Related Commands

- `/hollin:build` — Show project status (after setup)
- `/hollin:constitution` — Edit project constitution
- `/hollin:profile` — Generate/update project profile
