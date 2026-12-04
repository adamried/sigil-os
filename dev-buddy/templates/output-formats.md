# Dev Buddy — Canonical Output Formats

> **Single source of truth** for all visual formatting in Dev Buddy commands and skills.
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

## Welcome Screen (First Run — no `.dev-buddy/` directory)

```
Welcome to Dev Buddy! 👋
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Dev Buddy helps you build software through structured specifications.
No coding knowledge required — just describe what you want to build.

This project doesn't have Dev Buddy set up yet.

Run /dev-buddy:setup to get started.
```

## Status Dashboard (Configured Project)

```
📋 Project: {ProjectName}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Foundation    - {Stack summary}
✅ Constitution  - {N} articles defined
# Optional — shown only when audit_mode: true in .dev-buddy/config.yaml:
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
# Optional — shown only when audit_mode: true in .dev-buddy/config.yaml:
Audit Mode: Active | Entries: {n}

No active feature.

Describe what you want to build, or run /dev-buddy:build help for options.
```

The `Audit Mode` line is shown only when `audit_mode: true`. The entry count `{n}` is the number of `### [` markers in `.dev-buddy/audit-log.md` (each represents one logged event). If the log is empty or missing, show `Entries: 0`.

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

This is saved at /.dev-buddy/constitution.md. All AI agents will follow
these rules automatically.

To change it later, run /dev-buddy:constitution edit.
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
Dev Buddy Commands
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Primary Command:
  /dev-buddy:build                    Show status and next steps
  /dev-buddy:build "description"      Start building a new feature
  /dev-buddy:build PROJ-123           Start from a Jira/issue tracker ticket
  /dev-buddy:build continue           Resume where you left off
  /dev-buddy:build status             Detailed workflow status
  /dev-buddy:build help               Show this help

Companion Commands (terser invocations):
  /dev-buddy:dashboard          Project status overview (read-only)
  /dev-buddy:status             Detailed mid-workflow status (read-only)
  /dev-buddy:continue           Resume the current workflow

Pipeline Stage Commands (standalone, no auto-pipeline):
  /dev-buddy:spec               Write or manage a specification on its own
  /dev-buddy:tasks              Decompose an existing plan into tasks
  /dev-buddy:review             Run code or security review on demand
  /dev-buddy:export             Stakeholder-friendly feature summary

Project Commands:
  /dev-buddy:setup              Set up Dev Buddy in this project
  /dev-buddy:config             View/change configuration (track, mode)
  /dev-buddy:audit              View workflow audit log (when enabled)
  /dev-buddy:handoff            Generate engineer review package
  /dev-buddy:constitution       View/edit project principles
  /dev-buddy:learn              View, search, or review learnings
  /dev-buddy:connect            Connect to shared context repo
  /dev-buddy:profile            Generate or view project profile
  /dev-buddy:update             Check for Dev Buddy updates
  /dev-buddy:migrate            Move a Sigil OS project to Dev Buddy

Natural Language:
  Just describe what you want! Dev Buddy understands:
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
/dev-buddy:audit full     — show complete log
/dev-buddy:audit session  — current session details
/dev-buddy:audit clear    — archive and reset
```

---

## Usage

Before displaying any output to the user, verify:
1. Icons match the canonical set above (✅ 🔄 ⬚ ⚠️)
2. Separators are exactly 52-character `━` lines
3. Progress bars use the 10-block format
4. Overall layout matches the relevant template
