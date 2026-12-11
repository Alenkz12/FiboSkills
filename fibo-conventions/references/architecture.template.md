# {system/domain name} architecture

> **Purpose**: provide a readable, cross-feature system panorama — system context, boundaries & trade-offs, building blocks, end-to-end core flows, and milestone phasing.
> **Location**: `.fibo/docs/architecture/{topic}.md` (hyphen-lowercase English)
> **Writing principles**:
> - **Narrative thread & progressive disclosure**: open with the core problem, design concept, and system context; reveal structural details in layers and link deeper specs/decisions instead of dumping everything inline.
> - **Single-place explanation**: explain each core mechanism and its failure/recovery boundary once in its own flow section rather than repeating the same rule across constraint tables, option tables, exception matrices, and verification checklists.
> - **Structure & trade-offs over task checklists**: keep per-feature AC, detailed API parameters, file-level code diffs, and test-case suites in `.fibo/docs/specs/<feature>/`, `Why-not` essays in `.fibo/docs/decisions/`, and deferred engineering work in `.fibo/docs/backlog/`.

## 1. Problem, context & core model

{Summarize what problem this system solves, who/what interacts with it, and the core architectural model in concise prose. Pair with one high-level system context diagram (C4 Level 1/2).}

{If a system requirements document exists, summarize the few commitments that drive the architecture and link to their document with the relevant requirement IDs.}

```mermaid
flowchart LR
  caller_001["Caller / Client"] -->|request| core_service_002["Core Service"]
  core_service_002 -->|read/write| durable_store_003["Primary Store"]
  core_service_002 -->|async projection| derived_index_004["Derived Index"]
```

## 2. Boundaries, key trade-offs & assumptions

### 2.1 Scope & non-goals ({current milestone or target phase})

- **In scope**: {capabilities included in the current target milestone/phase}
- **Non-goals (explicitly out of scope)**: {what this architecture deliberately excludes right now}

### 2.2 Platform, trust & scale assumptions

- **Platform & deployment**: {supported OS/runtime/topology and isolation boundary}
- **Scale & quality assumptions (NFR)**: {expected data/traffic order of magnitude, latency/availability targets, and operational constraints}

### 2.3 Key architectural decisions

| Decision | Choice & rationale | Cost / prerequisite | ADR |
| --- | --- | --- | --- |
| D1: {decision title} | {what was chosen and why} | {accepted trade-off or operational precondition} | `ADR-NNNN` |
| D2: {decision title} | {what was chosen and why} | {accepted trade-off or operational precondition} | `ADR-NNNN` |

> Summarize each major decision here and link to its ADR under `.fibo/docs/decisions/`. Before delivering changes to `.fibo/docs/architecture/`, run the architecture delivery check in `conventions/docs-system.md` §3.2.

## 3. Building blocks & data layout

{Present the major modules/containers (C4 Level 2/3) and cross-feature storage boundaries. Do not list per-feature file edits (`src/...` New/Modified belongs in `specs/<feature>/design.md`).}

```mermaid
flowchart TD
  interface_layer_001["Interface Layer"] --> application_core_002["Application Core"]
  application_core_002 --> write_coordinator_003["Write Coordinator"]
  application_core_002 --> query_engine_004["Query Engine"]
```

| Module / area | Responsibility | Boundary |
| --- | --- | --- |
| {module-a} | {core role} | {what it owns and must not bypass} |
| {module-b} | {core role} | {what it owns and must not bypass} |

```text
{data-root-or-workspace-layout}/
├── {primary-content}/       # source of truth
└── {derived-or-state}/      # rebuildable index vs durable state
```

## 4. Core end-to-end flows

{Organize by major runtime flows (e.g., Read/Search, Controlled Write & Consistency, Recovery & Evolution). Explain each mechanism once in its subsection with one focused Mermaid diagram.}

### 4.1 {Flow 1: e.g., Read & retrieval}

{Concise narrative covering normal path, degraded/fallback behavior, and consistency guarantees.}

```mermaid
flowchart LR
  query_input_001["Query"] --> retrieval_step_002["Retrieve Candidates"]
  retrieval_step_002 --> verify_state_003["Verify Published State"]
  verify_state_003 --> response_out_004["Return Result"]
```

### 4.2 {Flow 2: e.g., Controlled write & recovery}

{Concise narrative covering write coordination, failure/crash boundary, and recovery invariant.}

```mermaid
flowchart TD
  write_req_001["Write Request"] --> validate_state_002{"Version valid?"}
  validate_state_002 -->|No| conflict_003["Return Conflict"]
  validate_state_002 -->|Yes| persist_op_004["Persist & Publish"]
```

## 5. Phasing & blocking open questions

### 5.1 Evolution phasing

- **{Current milestone / target phase}**: {minimum coherent end-to-end capability loop}
- **{Subsequent phase(s)}**: {deferred capabilities or scale-up steps, without hardcoding fixed future version constraints}

### 5.2 Open architectural questions

{List only unresolved choices that block architectural direction or cross-feature contracts (typically 3–7 items). Move feature-level details to `specs/` and deferred engineering items to `backlog/`.}

1. **{Question topic}**: {what needs to be decided and what it affects}

## 6. Related ADRs & documents

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/decisions/{NNNN}-{slug}.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/decisions/{NNNN}-{slug}.md
        </a>
    </span>
</div>

---
name: {system/domain name} architecture

update-time: {YYYY-MM-DD HH:mm}

description: {a one-sentence description of the system architecture, boundaries, core flows, and target scope}

---
