# {feature name} feature spec

> **Purpose**: a single feature's "what to do + why + acceptance criteria + implementation anchors", the authority for intended behavior and the upstream source of AC ↔ TC ↔ code tracking.
> **Location**: `.fibo/docs/specs/<feature-name>/spec.md`

## 1. Background and purpose (WHY)

{why this feature is needed; what problem it solves; what the cost of not doing it is}

## 2. Scope and Non-goals

- **In Scope (do)**:
  - ...
- **Out of Scope (do not)**:
  - ... (if linked to the Non-Goals of `constitution.md`, note it)

## 3. Acceptance criteria (EARS phrasing + implementation anchors)

> The five EARS phrasings:
> - `WHEN <trigger>, THE SYSTEM SHALL <response>` (event-driven)
> - `WHILE <state>, THE SYSTEM SHALL <response>` (continuous state)
> - `IF <condition>, THEN THE SYSTEM SHALL <response>` (conditional branch)
> - `WHERE <feature flag/context>, THE SYSTEM SHALL <response>` (scenario-scoped)
> - `THE SYSTEM SHALL <response>` (unconditional rule)

### AC-1: {one-line summary}

WHEN {trigger}, THE SYSTEM SHALL {expected behavior}.

**Implementation location** (the anchor is factual and may be reverse-updated; the signed AC remains authoritative when implementation behavior differs):

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-code-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-code-border); color: var(--tag-code-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#src/services/Foo.ts:120-155?class=code" style="color: inherit; text-decoration: none;">
            Code: src/services/Foo.ts:120-155
        </a>
    </span>
</div>

### AC-2: {next one}

...

## 4. Related documents

{If applicable, link to the system requirements document and cite the requirement IDs that this feature refines.}

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/specs/<feature-name>/test.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/specs/<feature-name>/test.md
        </a>
    </span>
</div>

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/architecture/{architecture-doc}.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/architecture/{architecture-doc}.md
        </a>
    </span>
</div>

## 5. Supplementary design context (optional)

Canonical HOW belongs in sibling design.md and HOW TO PROVE belongs in sibling test.md. Use this section only for brief requirement-side context that helps interpret the AC; complex designs split into the `design/` subdirectory.

---
name: {feature name} feature spec

update-time: {YYYY-MM-DD HH:mm}

description: {a one-sentence description of this feature's intended behavior, scope, and AC boundary, for retrieval}

---
