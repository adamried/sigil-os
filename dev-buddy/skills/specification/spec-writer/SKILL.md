---
name: spec-writer
description: Generates feature specifications from natural language descriptions. Invoke when user describes a feature, says "spec", "specify", or "write spec".
version: 1.2.0
category: specification
chainable: true
invokes: [clarifier, visual-analyzer]
invoked_by: [orchestrator, business-analyst, quick-spec]
tools: Read, Write, Edit, Glob, Grep
---

# Skill: Spec Writer

## Purpose

Transform natural language feature descriptions into structured specifications. This is the entry point for the spec-first development workflow.

## When to Invoke

- User describes a new feature or enhancement
- User runs `/dev-buddy:build "description"` to start a new feature
- User says "I want...", "We need...", "Build me..."
- Business Analyst agent receives a feature request

## Inputs

**Required:**
- `feature_description`: string — Natural language description of what to build

**Auto-loaded:**
- `constitution_path`: string — `/.dev-buddy/constitution.md` (loaded automatically)
- `project_context`: string — `/.dev-buddy/project-context.md` (loaded for context)

**Optional:**
- `visual_assets`: string[] — Paths to mockups, wireframes, or design files
- `existing_specs`: string[] — Paths to related specs for context
- `priority_override`: string — Force P1/P2/P3 classification

## Pre-Execution Check

Before starting, update `.dev-buddy/project-context.md`:
- Set **Current Phase** to `specify`
- Set **Feature** to the feature being specified
- Set **Spec Path** to the target spec directory (e.g., `/.dev-buddy/specs/###-feature/`)
- Set **Last Updated** to the current timestamp

If `.dev-buddy/project-context.md` does not exist, create it using the State Tracking format from the `/dev-buddy:build` command.

## Process

### Step 1: Context Gathering

```
1. Load constitution from /.dev-buddy/constitution.md
2. Load project context from /.dev-buddy/project-context.md
3. Scan /.dev-buddy/specs/ for existing features (avoid conflicts)
4. Determine next feature number (###)
```

### Step 2: Initial Analysis

Analyze the feature description to extract:

1. **Core Intent:** What is the user trying to accomplish?
2. **Target Users:** Who will use this feature?
3. **Key Capabilities:** What must the feature do?
4. **Implicit Requirements:** What's assumed but not stated?
5. **Potential Ambiguities:** What's unclear?

### Step 3: Visual Analysis (if assets provided)

If visual assets are provided:

```
1. Invoke visual-analyzer skill for each asset
2. Extract UI requirements from mockups
3. Identify interactive elements
4. Note accessibility requirements from design
5. Merge findings into requirements
```

### Step 4: Spec Generation

Using the template and analysis:

```
1. Load template from /templates/spec-template.md
2. Generate feature name and ID
3. Write summary (2-3 sentences)
4. Create user scenarios (P1/P2/P3)
5. Define functional requirements (FR-001, FR-002...)
6. Identify key entities
7. Define success criteria
8. List out-of-scope items
9. Flag ambiguities as open questions
```

#### When the Spec Is Already Approved

If the chain context has `routing_hints.spec_is_approved: true`, the input is a ticket written by PO Buddy from an approved PRD. Record it. Do not redesign it.

- Copy the ticket's requirements and acceptance criteria into the spec as written, with their IDs exactly as given (`FR-3` stays `FR-3`, `AC-PAY-1` stays `AC-PAY-1`). Do not renumber them into this template's `FR-001` style.
- Copy the ticket's "do not build" items into the out-of-scope list.
- Do not add requirements, drop requirements, or reinterpret scope. If something looks missing or wrong, flag it as an open question for the PO. Do not fix it yourself.
- Add the design references from `po_ticket.design` under the user scenarios they belong to.

### Step 5: Constitution Validation

Verify spec against constitution:

```
1. Check technology references match constitution
2. Verify security requirements included
3. Ensure accessibility requirements addressed
4. Flag any constitution conflicts
```

### Step 6: Create Feature Directory

```
1. Create /.dev-buddy/specs/###-feature-name/ directory
2. Write spec.md to directory
3. Update project-context.md with new feature
```

### Step 7: Ambiguity Assessment

If ambiguities detected:

```
1. List ambiguities in Open Questions section
2. Flag spec as requiring clarification
3. Prepare handoff data for clarifier skill
```

## Outputs

**Artifact:**
- `/.dev-buddy/specs/###-feature-name/spec.md` — Complete feature specification

**Handoff Data:**
```json
{
  "spec_path": "/.dev-buddy/specs/001-user-auth/spec.md",
  "feature_id": "001",
  "feature_name": "user-auth",
  "ambiguity_flags": [
    "FR-003: Edge case for expired tokens unclear",
    "Authentication method (session vs JWT) not specified"
  ],
  "requires_clarification": true,
  "priority_requirements": ["FR-001", "FR-002"],
  "constitution_conflicts": [],
  "visual_assets_analyzed": 0,
  "estimated_complexity": "standard"
}
```

## Spec Quality Checklist

Before completing, verify:

- [ ] Summary clearly explains what and why
- [ ] At least one P1 user scenario defined
- [ ] All P1 scenarios have acceptance criteria
- [ ] Key entities identified with attributes
- [ ] Success criteria are measurable
- [ ] Out of scope explicitly lists exclusions
- [ ] Ambiguities flagged, not assumed
- [ ] Constitution requirements reflected

## Human Checkpoints

- **Review Tier:** User reviews spec before proceeding
- Ambiguities trigger clarification phase
- User confirms priority classifications

## Error Handling

| Error | Resolution |
|-------|------------|
| Constitution not found | Prompt user to run `/dev-buddy:constitution` first |
| Feature number conflict | Increment to next available number |
| Description too vague | Ask for more detail before generating |
| Template not found | Use embedded fallback template |

## Example Invocations

**Simple:**
```
User: /dev-buddy:build "Add user authentication with login and logout"
```

**With context:**
```
User: I need a feature that lets users log in with their email and password,
      stay logged in across browser sessions, and log out from any page.
      They should see an error if credentials are wrong.
```

**With visuals:**
```
User: /dev-buddy:build "Create the checkout flow based on these mockups"
      [attached: checkout-step1.png, checkout-step2.png]
```

## Integration Points

- **Invokes:** `clarifier` when ambiguities detected
- **Invokes:** `visual-analyzer` when visual assets provided
- **Invoked by:** `orchestrator` for feature requests
- **Hands off to:** `clarifier` or `technical-planner`

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.2.0 | 2026-12-04 | Approved specs: tickets from PO Buddy are recorded as written, IDs kept, no scope changes |
| 1.1.0 | 2026-03-11 | Moved from workflow/ to specification/ category |
| 1.0.0 | 2026-01-20 | Initial release |
