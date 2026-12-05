# Glossary

Plain-English definitions for terms used in Hollin. If a word sounds technical, you'll find it here.

---

## Workflow Terms

| Term | What It Means |
|------|---------------|
| **Acceptance Criteria** | The checklist a feature must pass to be considered done |
| **Clarification** | A question-and-answer round that removes confusion from requirements |
| **Constitution** | Your project's rulebook — the standards that all features must follow |
| **Entity** | A type of data your app stores, like a User, Product, or Order |
| **Functional Requirement** | A specific thing the system must do (e.g., "show a login form") |
| **Handoff** | A package of documents passed to engineers so they can start building |
| **Non-Functional Requirement** | How well the system must work — speed, security, or accessibility |
| **Phase** | One stage of the workflow: Assess, Specify, Clarify, Plan, Tasks, Implement, or Review. (Validation runs automatically within the Implement phase after each task.) |
| **Specification (Spec)** | A written plan that describes what a feature should do — the "what," not the "how" |
| **Track** | The workflow path Hollin picks based on size: Quick (small), Standard (medium), or Enterprise (large) |
| **User Scenario** | A short story: "As a [person], I want to [do something] so that [benefit]" |

---

## Priority and Status Terms

| Term | What It Means |
|------|---------------|
| **P1 / P2 / P3** | How important something is: P1 = must have, P2 = should have, P3 = nice to have |
| **Blocker** | A problem that stops all progress until someone fixes it |
| **Human Checkpoint** | A pause in the workflow where Hollin waits for your approval before continuing |

---

## Technical Terms

| Term | What It Means |
|------|---------------|
| **API Endpoint** | A web address where your app sends or receives data — like a mailbox for software |
| **CLI** | Command Line Interface — the text-based window where you type commands |
| **Lint / Format** | Tools that check and fix code style automatically — like spell-check for code |
| **Plugin** | An add-on that gives a program new features. Hollin has packages for Claude Code and Codex. |
| **Plugin Cache** | Codex's installed copy of a plugin. Reinstall or use a development cachebuster after changing a local plugin source. |
| **QA Loop** | An automatic fix-and-check cycle that runs up to 5 times before asking for help |
| **Repository (Repo)** | A folder tracked by Git (version control software) that stores your project's history |
| **Skill Mention** | The Codex form for invoking a skill, such as `$hollin:build`; it corresponds to a Claude slash command such as `/hollin:build`. |
| **Hook Trust** | Your decision to allow a plugin's event-triggered scripts to run. Hollin hooks are advisory and fail open, but should still be reviewed before trust is granted. |
| **Workflow Mode vs. Permission** | Hollin's mode controls workflow pacing; Codex sandboxing, approvals, and managed policy control what actions are permitted. One never widens the other. |
| **WCAG** | Web Content Accessibility Guidelines — the international standard for making websites usable by everyone, including people with disabilities. Hollin targets WCAG AA (the middle level) by default. |

---

## Configuration Terms

| Term | What It Means |
|------|---------------|
| **Personal Config** | Your personal settings. Hollin reads from three layers in order: built-in defaults → `~/.hollin/config.yaml` (your global preferences across all projects) → `.hollin/config.yaml` (this project's overrides). Project wins over global. Both YAML files are gitignored. |
| **Global Config** | `~/.hollin/config.yaml` — settings that apply to every Hollin project on your machine. Useful when you always want technical track or audit mode regardless of project. Edit with `/hollin:config set --global <key> <value>`. |
| **Project Config** | `.hollin/config.yaml` — settings just for this project. Wins over global. Edit with `/hollin:config set <key> <value>`. |
| **User Track** | A setting that controls how Hollin communicates with you: `non-technical` (plain English, auto-decides technical details) or `technical` (shows implementation details, trade-offs, and specialist names) |
| **Execution Mode** | A setting that controls how Hollin runs the workflow: `automatic` (Hollin chooses, asks at standard checkpoints), `directed` (you choose specialists and approaches — requires technical track), or `autonomous` (runs end-to-end without per-step prompts; safety gates still pause; ends with a cumulative diff review — requires technical track). |
| **Autonomous Mode** | The execution mode where Hollin runs the entire pipeline without per-step prompts. Safety gates still pause: constitution violations, security blockers, code review "Request changes," QA fix-loop exhaustion, out-of-scope file detection, and fatal errors. Ends with a mandatory cumulative-diff review of the full feature branch. |
| **Safety Gates** | The set of conditions that pause autonomous mode regardless of mode: constitution violations, security blockers (Critical/High), code review blockers, QA fix-loop exhaustion, override expirations, out-of-scope file detection, and fatal errors. |
| **Verified Commit** | A feature-level git commit produced by the full pipeline after security review passes. Format: `verified: <feature> security pass`. References the per-feature security report at `.hollin/specs/<feature>/security.md`. Quick Flow doesn't emit verified commits. |
| **Per-Task Commit** | A git commit produced after each task completes QA validation. Uses Conventional Commits format and references any ticket key from the branch. Out-of-scope file changes are surfaced for explicit include/stash/discard decision before commit. |
| **Feature Branch** | The git branch Hollin creates at the start of implementation, before any task commits. Named per constitution Article 2 if defined, else `hollin/<spec-dir-name>` (e.g., `hollin/003-user-auth`). Local until the push/PR checkpoint at the end. |
| **Feature-Level Status** | A table in `tasks.md` tracking gates that apply to the whole feature (QA, code review, security, verification commit) separately from per-task status. Quick Flow marks security + verification as `[—] N/A (Quick Flow)`. |
| **Audit Mode** | An optional setting that logs every workflow step. Useful for reviewing what happened after a workflow completes. Enable with `/hollin:config set audit_mode true`. |
| **Audit Log** | Per-session audit files at `.hollin/audit/<timestamp>_<feature-slug>.md`. Earlier single-file logs (`.hollin/audit-log.md`) are auto-migrated to the new directory layout on first audit interaction. View with `/hollin:audit` (subcommands: `latest`, `list`, `trace`, `agent`, `events`, `clear`). |
| **Specialist** | A domain-specific overlay that customizes a base agent's behavior for a particular type of work (e.g., an API Developer specialist makes the Developer agent focus on API contracts and backwards compatibility) |
| **Base Agent** | One of the 9 core agents (like Developer or QA Engineer) that a specialist extends with domain-specific behavior |
| **Specialist Selection** | The process of matching a task to the most appropriate specialist based on what files it touches and what it's about |

---

## Hollin-Specific Terms

| Term | What It Means |
|------|---------------|
| **Agent** | An AI specialist that handles one type of work (e.g., Business Analyst, QA Engineer) |
| **Chain** | A sequence of skills that run together to complete a workflow |
| **Orchestrator** | The central agent that reads your request and sends it to the right specialist |
| **Skill** | A single, reusable ability an agent can use (e.g., "write a spec" or "check code quality") |

---

## Shared Context Terms

| Term | What It Means |
|------|---------------|
| **Shared Context** | A system that syncs learnings and standards across multiple code projects through a shared GitHub repository |
| **Shared Repo** | A GitHub repository that stores learnings and standards shared between projects (e.g., `my-org/platform-context`) |
| **Sentinel File** | The local connection file (`~/.hollin/registry.json`) that maps your projects to their shared repo |
| **Shared Standards** | Organizational rules stored in `shared-standards/` in the shared repo. Applied automatically to project constitutions during setup, connection, and session start via `@inherit` markers |
| **@inherit** | A marker in your constitution (e.g., `<!-- @inherit: shared-standards/security.md -->`) that tells Hollin to pull in standards from the shared repo. Applied automatically during setup and connection — you do not need to add these by hand |
| **@inherit-start / @inherit-end** | Markers that bracket the auto-managed content from a shared standard. Content between these markers is refreshed from the shared repo at every session start. Do not edit content between these markers — use the `### Local Additions` section below them instead |
| **@inherit-pending** | A placeholder marker inserted when a constitution references a shared standard file that does not exist yet in the shared repo. Replaced automatically when the file is created |
| **Discrepancy Detection** | An automatic check that runs after standards are expanded. Flags conflicts between shared standards and local rules — for example, a shared standard requiring 80% test coverage while the local rule says 60% |
| **Enforcement Level** | A tag on a shared standard that controls how strictly it's applied: **required** (must adopt, blocks if missing), **recommended** (suggested, shows warnings on conflict), or **informational** (reference only, not added to constitution). Set in the standard file's frontmatter. Defaults to recommended if not specified |
| **Required Standard** | A shared standard with enforcement level "required" — your organization mandates this rule. It's auto-applied during setup and connection, and missing it blocks your session until resolved |
| **Recommended Standard** | A shared standard with enforcement level "recommended" — suggested but optional. Applied by default but you can opt out. Conflicts show warnings, not blocks |
| **Informational Standard** | A shared standard with enforcement level "informational" — available for reference in the shared repo but not added to your constitution. No warnings or blocks |
| **Integration Adapter** | A configuration that connects Hollin to an external tool (like Jira or Linear). Stored in the shared repo's `integrations/` directory and imported to your project during setup or connection |
| **Ticket-Driven Entry** | Starting a Hollin workflow from an external ticket (e.g., `/hollin:build PROJ-123` instead of describing a feature in plain text). Hollin fetches the ticket details, categorizes the work type, and routes it through the appropriate workflow |
| **Ticket Loader** | The skill that fetches ticket data from an external tool, enriches it with parent/epic context, categorizes the work type, and hands the enriched context to the main workflow |
| **Ticket Key** | The identifier for a ticket in an external tool (e.g., `PROJ-123` for Jira). Follows the pattern of uppercase letters followed by a dash and numbers |
| **Override** | A temporary exception to a constitution rule, recorded in `/.hollin/waivers.md`. Overrides have an expiration date (or are permanent) and affect how QA validation and code review handle findings for the overridden article. Expired overrides revert to the original rule automatically |
| **Handoff-Back** | The automatic process of updating the originating external ticket after a feature completes. Posts a summary comment, transitions the ticket status, and links artifacts. Only happens for ticket-driven workflows |
| **Adapter Write Protocol** | The part of an integration adapter that writes data back to external tools (posting comments, transitioning statuses, linking artifacts). Write protocols are always non-blocking — failures produce warnings, not halts |
| **Offline Queue** | When the shared repo is unreachable, learnings save locally and sync automatically on your next session start |
| **Project Profile** | A YAML file (`.hollin/project-profile.yaml`) that describes your project's tech stack, exposed APIs, consumed dependencies, and sibling relationships — used by agents for context and cross-repo impact warnings |
| **Profile: Databases** | Optional profile section listing the datastores the project depends on (e.g., PostgreSQL, Redis) with a brief description of each store's purpose |
| **Profile: API Surface** | Optional profile section describing the exposed route modules or endpoint groups, with path prefixes and brief descriptions |
| **Profile: Auth Model** | Optional profile section describing the project's authentication and authorization approach — type (JWT, OAuth2, session, etc.), description, and user roles |
| **Profile: Domain Glossary** | Optional profile section defining project-specific business terms that have meanings unique to this project (e.g., "Listing" means something specific here) |
| **Profile: Project Structure** | Optional profile section annotating key top-level directories with brief descriptions of what each one contains or does |

---

*Don't see a term? Check the [User Guide](user-guide.md) or [Command Reference](command-reference.md).*
