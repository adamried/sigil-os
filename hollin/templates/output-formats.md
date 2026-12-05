# Hollin — Canonical Output Formats

> **Single source of truth** for all visual formatting in Hollin commands and skills.
> Before displaying output, verify it matches the templates in this file.

## Icons

| Icon | Meaning |
|------|---------|
| ✅ | Complete |
| 🔄 | In Progress |
| ⬚ | Not Started |
| ⚠️ | Blocked / Needs Attention |

## Separator

Use a 52-character full-width dash for all section separators:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Do NOT use `=`, `-`, or shorter/longer separators.

## Progress Bar

10-block bar with percentage:

```
[██████░░░░] 60%
```

Each `█` represents 10%. Use `░` for remaining.

---

## Welcome Screen (First Run — no `.hollin/` directory)

```
Welcome to Hollin! 👋
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Hollin helps you build software through structured specifications.
No coding knowledge required — just describe what you want to build.

This project doesn't have Hollin set up yet.

Run /hollin:setup to get started.
```

## Status Dashboard (Configured Project)

```
📋 Project: {ProjectName}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Foundation    - {Stack summary}
✅ Constitution  - {N} articles defined
# Optional — shown only when audit_mode: true in .hollin/config.yaml:
Audit Mode: Active | Entries: {n}

Active Feature: "{Feature Name}"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Specification - Complete ({N} requirements)
✅ Clarification - {N} questions resolved
🔄 Planning      - In progress
⬚ Tasks         - Waiting
⬚ Implementation

Next: {Plain language next step}

Continue with {current phase}? (Y/n)
```

When no active feature:

```
📋 Project: {ProjectName}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Foundation    - {Stack summary}
✅ Constitution  - {N} articles defined
# Optional — shown only when audit_mode: true in .hollin/config.yaml:
Audit Mode: Active | Entries: {n}

No active feature.

Describe what you want to build, or run /hollin:build help for options.
```

The `Audit Mode` line is shown only when `audit_mode: true`. The entry count `{n}` is the number of `### [` markers in `.hollin/audit-log.md` (each represents one logged event). If the log is empty or missing, show `Entries: 0`.

## Profile View

```
Project Profile: {name}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{description}

Tech Stack:
  Languages: {languages}
  Frameworks: {frameworks}
  Infrastructure: {infrastructure}
  Testing: {testing}

Exposes:
  - [{type}] {description}

Consumes:
  - [{type} from {source}] {description}

Depends On:
  - {project}

Contacts: {owner} / {team}

# Optional sections — shown only when present in profile:

Databases:
  - {name}: {purpose}

API Surface:
  - /{route}: {description}

Auth Model: {type}
  {description}
  Roles: {role1}, {role2}

Domain Glossary:
  {Term}: {Definition}

Project Structure:
  {dir/}: {purpose}
```

## Constitution Summary

```
Your constitution is ready!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Here's what I set up:

**Tech Stack:** {Language} + {Framework} + {Database}

**Quality Level:** {Project Type}
- Testing: {plain description}
- Security: {plain description}
- Reviews: {plain description}

**Accessibility:** {plain description}

This is saved at /.hollin/constitution.md. All AI agents will follow
these rules automatically.

To change it later, run /hollin:constitution edit.
```

## Learnings Summary

```
Project Learnings
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Patterns ({X}/30):
  • {pattern description}
  ...

Gotchas ({Y}/30):
  • {gotcha description}
  ...

Recent Decisions ({Z}/20):
  • [{date}] {decision description}
  ...

Active Features: {N}
  • {feature-id} ({count} notes)
```

## Help Output

```
Hollin Commands
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Primary Command:
  /hollin:build                    Show status and next steps
  /hollin:build "description"      Start building a new feature
  /hollin:build PROJ-123           Start from a Jira/issue tracker ticket
  /hollin:build continue           Resume where you left off
  /hollin:build status             Detailed workflow status
  /hollin:build help               Show this help

Companion Commands (terser invocations):
  /hollin:dashboard          Project status overview (read-only)
  /hollin:status             Detailed mid-workflow status (read-only)
  /hollin:continue           Resume the current workflow

Pipeline Stage Commands (standalone, no auto-pipeline):
  /hollin:spec               Write or manage a specification on its own
  /hollin:tasks              Decompose an existing plan into tasks
  /hollin:review             Run code or security review on demand
  /hollin:export             Stakeholder-friendly feature summary

Project Commands:
  /hollin:setup              Set up Hollin in this project
  /hollin:config             View/change configuration (track, mode)
  /hollin:audit              View workflow audit log (when enabled)
  /hollin:handoff            Generate engineer review package
  /hollin:constitution       View/edit project principles
  /hollin:learn              View, search, or review learnings
  /hollin:connect            Connect to shared context repo
  /hollin:profile            Generate or view project profile
  /hollin:update             Check for Hollin updates
  /hollin:migrate            Move a Sigil OS project to Hollin

Natural Language:
  Just describe what you want! Hollin understands:
  - "I want to add dark mode"
  - "Build me a dashboard"
  - "What am I working on?"
  - "Keep going" / "Continue"
```

## Feature Complete

```
Feature Complete: "{Feature Name}" ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Tasks: {N} completed
Code review: {Status} ({blockers} blockers, {warnings} warnings, {suggestions} suggestions)
Spec: {spec_path}
{If learnings captured: Learnings captured: {N} patterns, {N} gotchas}
```

## Audit Log Summary

```
Audit Log — Latest Session
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Feature: {Feature Name}
Started: {timestamp}
Track:   {track} (complexity: {score})

Phases completed:
  ✅ Specification    — {outcome summary}
  ✅ Clarification    — {outcome summary}
  ✅ Planning         — {outcome summary}
  ✅ Implementation   — {N} tasks completed
  ✅ Code Review      — {outcome summary}
  ✅ Security Review  — {outcome summary or "Skipped"}

Duration: ~{duration}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
/hollin:audit full     — show complete log
/hollin:audit session  — current session details
/hollin:audit clear    — archive and reset
```

---

## Usage

Before displaying any output to the user, verify:
1. Icons match the canonical set above (✅ 🔄 ⬚ ⚠️)
2. Separators are exactly 52-character `━` lines
3. Progress bars use the 10-block format
4. Overall layout matches the relevant template
