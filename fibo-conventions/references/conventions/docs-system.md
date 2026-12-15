# The `.fibo/docs/` document system

> This file is part of the `fibo-conventions` skill. Use it when creating or classifying a file under `.fibo/docs/` or working on system requirements or architecture.
>
> **General principle**: all software-engineering development documents are **funneled uniformly** under `.fibo/docs/`; MD design docs are no longer scattered in the project root, `src/`, etc. (except project-level generic meta files like `README.md`, `CHANGELOG.md`).

## 1. Directory structure and responsibilities

```
.fibo/docs/
├── requirements/           # Project-level goals, system scope, capabilities, and quality requirements
│   └── {system}.md          # System requirements spanning features and milestones
├── specs/                  # Feature specs: sliced vertically by feature, one directory per feature
│   ├── <feature>/
│       ├── spec.md         # WHAT / WHY / AC + implementation anchors (mandatory)
│       ├── design.md       # HOW, single-feature design (produced by fibo-writing-plan, participates in sync)
│       ├── test.md         # HOW TO PROVE, AC ↔ TC + TDD + final evidence (produced through fibo-testing, participates in sync)
│       ├── plan.md         # Task list, tasks split by AC + TC (produced by fibo-writing-plan, participates in sync)
│       ├── diff.md         # Hunk-level diff explanation record after implementation is done (produced by fibo-recording-diff, participates in sync)
│       └── design/         # HOW, split by topic only for extremely complex features (optional)
│           ├── arch.md
│           ├── data-model.md
│           └── api.md
│   └── <epic-feature>/     # Big-feature directory: used when the change surface is too large and needs splitting first (see §3.1)
│       ├── spec.md         # Epic spec: overall goal + high-level AC + sub-feature boundaries + Non-goals (mandatory)
│       ├── design.md       # Splitting design: how to split / dependency order / total AC ↔ sub-feature mapping / status table
│       ├── test.md         # Master AC verification + cross-sub-feature integration/E2E cases and evidence
│       │                   #   design.md must contain "## Sub-feature splitting"; the big-feature directory has no plan.md / diff.md
│       ├── <sub-feature-1>/ # Sub-feature: the standard quintet (spec / design / test / plan / diff), same structure as <feature>/
│       └── <sub-feature-2>/
├── architecture/           # Cross-feature global view (system architecture, module dependencies, deployment)
├── decisions/              # ADR: architecture / choice decision records (incl. Why-not)
├── reports/                # One-off output: investigation / codebase analysis / audit / performance / retrospective
│   ├── {YYYY-MM-DD}-{topic}.md         # Single-file report: when one investigation produces only one, place it directly under reports/ (date prefix + topic)
│   └── {investigation-name}/           # Multi-file investigation: when one investigation produces ≥ 2 reports, create a subdirectory to group them (directory name without date)
│       ├── README.md                   #   [the only fixed file] directory navigation: list what files are in this directory + a one-line summary of each
│       ├── findings.md                 #   The rest are all report files named semantically by topic (no date prefix needed)
│       └── recommendations.md
├── backlog/                # Deliberately deferred leftover TODOs: valuable in the future, but insufficient conditions now or deferred after a trade-off
│   ├── {topic}.md                      # TODO entry: filename uses only the topic, no date; records value / deferral reason / prerequisites / related anchors
│   └── {topic}--done.md                # After completion: filename appends --done, and backfills the "landing feature" section
├── ideas/                  # The user's brainwaves: feature points / optimization points that pop up in conversation, persisted only when the user explicitly asks to "record an idea"
│   ├── {topic}.md                      # Idea entry: named like backlog (only the topic, no date); records scenario / idea / feasibility assessment / clarification log
│   └── {topic}--done.md                # After the related feature lands: filename appends --done, and backfills the "related landing feature" section
└── (optional) index.md     # Top-level index of system requirements, active specs, and ADRs
```

---

## 2. The meaning of each directory and its traditional software-engineering counterpart

| Directory | Meaning | Traditional counterpart | Lifecycle |
| --- | --- | --- | --- |
| `requirements/{system}.md` | The system's purpose, stakeholders, scope, observable commitments, and milestone outcomes | System Requirements Specification (SyRS) | Living document, updated as system goals, scope, and commitments are agreed |
| `specs/<feature>/spec.md` | A single feature's "what to do + why + acceptance criteria + implementation anchors" | Requirements spec (SRS) + acceptance criteria | **Living contract**, continuously synced with the code |
| `specs/<feature>/design.md` | A single feature's "how to do it": goals / key design decisions (each ↔ AC) / file list / interface contracts / interaction with existing modules | Detailed design (DDD) | **Living contract**, generated by `fibo-writing-plan`, consistency-checked at commit-sync |
| `specs/<feature>/test.md` | A feature's "how to prove it": AC ↔ TC, risk/level strategy, TDD mode, canonical commands, test-artifact access, final gates, latest evidence and waivers | Test & verification plan + concise test report | **Living contract**, shaped before plan by `fibo-testing`, consumed during execution, refreshed from real verification; its oracle follows signed spec, not current code |
| `specs/<feature>/plan.md` | A single feature's implementation task list: each task has AC / TC / TDD mode / test.md contract reference / artifact access / writable files / acceptance / status | Implementation plan / task breakdown | **Living contract**, generated by `fibo-writing-plan`, consumed by `fibo-executing-plan` and its status refreshed, participates in sync at commit-sync |
| `specs/<feature>/diff.md` | Hunk-level explanation after implementation and final verification: recommended reading order / code anchors / hunk design logic / cross-file Mermaid main line | Implementation diff record / review aid | **Living contract**, generated or refreshed by `fibo-recording-diff` from the real diff, participates in sync equally with spec/design/test/plan; does not replace test evidence or plan status |
| `specs/<feature>/design/*.md` | Sub-designs split by topic for extremely complex features | Detailed design (DDD) | Living contract, updated mainly during major refactors |
| `specs/<epic>/spec.md` | The epic spec of a big feature: overall goal + high-level AC + sub-feature boundary division | Large-feature requirements spec | **Living contract**, the upstream source of truth for sub-feature specs |
| `specs/<epic>/design.md` | The **splitting design** of a big feature: how to split / why split this way / dependency order / total AC ↔ sub-feature mapping / sub-feature status table; **no implementation details** | System-level outline design | **Living contract**, the status table is written back after each sub-feature completes |
| `specs/<epic>/test.md` | Master AC verification allocation plus cross-sub-feature integration/E2E cases and overall evidence | System verification plan + evidence | **Living contract**, updated as sub-features land; no task-level implementation detail |
| `specs/<epic>/<sub-feature>/*` | The standard quintet of a sub-feature, rules identical to `specs/<feature>/` | Same as the rows above | Same as the rows above |
| `architecture/*.md` | A cross-feature system panorama (module dependencies, deployment topology, shared infrastructure) | System architecture document (SAD) / IEEE 1471 | Living contract, updated per milestone |
| `decisions/{NNNN}-{slug}.md` | A decision's final choice + rejected options (Why-not) | ADR (Michael Nygard) | **Immutable**, when overturned create a new ADR and mark `superseded by` |
| `reports/{YYYY-MM-DD}-{topic}.md` | **Snapshot-style** conclusions such as investigation / codebase analysis / audit / performance / retrospective | Investigation report / codebase analysis report / Post-Mortem | **Snapshot**, does not participate in reverse sync |
| `backlog/{topic}.md` | A deliberately deferred leftover TODO: value + why deferred + prerequisites + related anchors; renamed `--done` on completion and backfills the landing feature | Tech debt / TODO backlog / Someday-Maybe | **Status entry**: `pending → done`, does not enter the quintet sync; when work starts, separately create `specs/<feature>/` |
| `ideas/{topic}.md` | The user's brainwave: scenario + idea (self-consistent statement) + feasibility assessment (conclusion after reading code) + clarification log; renamed `--done` after the related feature lands | Requirement germination / inspiration capture / requirement clarification record | **Status entry**: `clarifying → clarified → (implementing) → done`, does not enter the quintet sync; persisted only when the user explicitly asks; when promoted to a formal feature, separately create `specs/<feature>/` |

---

## 3. Key decision rules

- **Project-level system requirements** → use §3.3 and `requirements/{system}.md` for system purpose, scope, and cross-feature commitments.
- **New feature / feature-level requirement** → create `<feature>/spec.md` under `specs/`, AC uses EARS phrasing
- **The change surface is too large and can be split into multiple small features** → go through the §3.1 big-feature splitting mode: first create `specs/<epic>/` (epic spec + splitting design), then create sub-feature directories under it
- **A feature's design / verification / task breakdown** → after the spec is signed, call `fibo-writing-plan`, which uses `fibo-testing` Shape to produce `design.md` + `test.md` + `plan.md` in the same directory; only extremely complex features split design sub-files by topic
- **The final verification contract and evidence** → `test.md` exists before implementation, drives TDD during execution, and is refreshed by `fibo-testing` Verify from real commands before diff recording
- **The diff explanation record after implementation and verification** → call `fibo-recording-diff` to produce `diff.md`; it explains real hunks, is not written to `reports/`, and does not backfill AC, test oracle/results, or design decisions
- **Living-contract drift / conflict** → use typed truth sources: signed spec for intended behavior and oracle; approved design for design intent; current code/config for implementation paths/interfaces; real test execution for results. If code conflicts with intended behavior, report an implementation nonconformance instead of silently rewriting spec/test. Preserve stale implementation-detail history where useful.
- **Cross-feature** or global architecture → `architecture/`
- **"Why choose A not B"** → create a new ADR under `decisions/`, **must contain a Why-not section**
- **One-off investigation / codebase analysis / audit / retrospective** → `reports/`, filename carries year-month, **does not participate in reverse sync**
  - When the user asks to write an "investigation report / research report / analysis report" and the content includes codebase structure analysis, module relationship mapping, code-reference evidence, codebase analysis conclusions, treat it as a report too, land it in `reports/`, do not scatter it in the project root or the source directory
  - Report-type artifacts have **no fixed template**: the AI should organize sections and depth freely per the user's question; but key code logic, flow-diagram logic, code references, and document references must read and follow `references/tagRule.prompt.md`
  - **Single output** → land it directly at `reports/{YYYY-MM-DD}-{topic}.md` (date prefix + topic, `{topic}-{YYYYMM}.md` is forbidden)
  - **Multiple outputs** (one investigation needs ≥ 2 reports split: overview / data / recommendations / sub-topics etc.) → you **must** first create a `reports/{investigation-name}/` subdirectory and then place files; do not lay multiple same-prefix MD flat in the `reports/` root
  - **Creating a directory under `reports/` requires adding a README** (only for `.fibo/docs/reports/`): whenever you create a subdirectory under `reports/`, you **must** add a `README.md` inside it, collecting and summarizing all report files produced by this investigation, explaining the directory's purpose, which files it contains, and a one-line summary of each; after adding a report you must go back and update the `README.md` list. Other quadrants (specs / architecture / decisions) are not bound by this rule
- **Deliberately deferred leftover TODO / tech debt / "worth doing in the future but not now"** → `backlog/`, start with `references/backlog.template.md`
  - Applicable scenario: during development you identify something **valuable in the future** but with **insufficient conditions now** or **deferred after a trade-off**, and need to keep a record of "why not now + under what conditions to pick it up again"
  - Boundaries with other quadrants: **not a spec** (no AC, does not enter the quintet sync); **not an ADR** (not a finalized architecture decision); **not a report** (not a one-off investigation snapshot)
  - The file must record: **TODO value** / **why it was not done then** (insufficient conditions or a trade-off) / **prerequisites** (decidable, work can start once met) / **related anchors** (feature directory, docs, code, references follow `references/tagRule.prompt.md`)
  - **Naming without date**: the filename uses only the topic in hyphen-lowercase English (`{topic}.md`), **different** from the reports date-prefix rule; backlog is laid flat under `backlog/`, with no multi-file subdirectory + README requirement like reports
  - **Status values**: the top `Status` has four states `pending` (to do) / `implementing` (prerequisites met, spec created and work started) / `done` (completed) / `won't-do` (dropped after re-review)
  - **State transitions**:

  ```mermaid
  stateDiagram-v2
      [*] --> Pending: "identified during development<br/>filed as backlog/{topic}.md"
      Pending --> Pending: "prerequisites unmet<br/>periodic re-review"
      Pending --> Implementing: "prerequisites met<br/>create specs feature dir and build"
      Pending --> WontDo: "dropped after re-evaluation"
      Implementing --> Done: "feature shipped<br/>backfill Section 5, rename with --done suffix"
      Done --> [*]
      WontDo --> [*]
  ```

  - **Completion transition**: when work actually starts, separately create `specs/<feature>/` to implement; after implementation, go back to this entry and backfill the "Completion backfill" section (landing feature + differences), rename the **file from `{topic}.md` to `{topic}--done.md`**, change the top Status to `done`, and add the Done date (if dropped, change to `won't-do`, filename without `--done`)
- **The user's brainwaves / inspiration / "it'd be great if this could ..."** → `ideas/`, start with `references/ideas.template.md`
  - **Persistence trigger**: only write a file **when the user explicitly says "record my idea / note down this idea / save this thought"**. Daily chit-chat, a casual mention without asking to record, is not persisted proactively (to avoid archiving every riff as an idea)
  - Applicable scenario: a **feature point / optimization point / spark of inspiration** the user throws out during conversation, not yet shaped, not yet decided whether to do, needing to be captured first and clarified slowly
  - **Persistence is a requirement-clarification activity, not a one-off record**: the agent must go **back and forth with the user asking questions**, until the §1 scenario + §2 idea read as **self-consistent, with clear boundaries**; undecided points hang one by one in §4 "open questions", Status stays `clarifying` until the open questions are cleared
  - **Faithful scenario recording**: faithfully restore the real scenario and pain point when the user's idea popped up, do not rush to fill in a solution for them
  - **The feasibility assessment must read code**: the §3 conclusion is **not allowed from memory**, you must actually read the relevant code (can dispatch an Explore sub-agent) before giving `feasible / conditionally feasible / not feasible for now`, and leave a related code anchor (following `references/tagRule.prompt.md`)
  - Boundaries with other quadrants: **earlier and coarser than backlog** — backlog is a deferral decision that is "already judged worth doing, just deferred (with clear prerequisites)"; ideas is an idea germ that is "not yet judged, needs clarification + feasibility assessment". Once an idea is clarified and mature, it can be promoted to a backlog TODO, or go directly into `fibo-brainstorming` for a spec. **Not a spec** (no AC, does not enter the quintet sync); **not an ADR / report**
  - **Naming like backlog**: the filename uses only the topic in hyphen-lowercase English (`{topic}.md`), no date; laid flat under `ideas/`, with no subdirectory + README requirement
  - **Status values**: the top `Status` has five states `clarifying` (clarifying, logic not yet self-consistent) / `clarified` (clarified, logic self-consistent, feasibility assessment done) / `implementing` (promoted to a spec and work started) / `done` (the related feature has landed) / `won't-do` (dropped after re-review)
  - **State transitions**:

  ```mermaid
  stateDiagram-v2
      [*] --> Clarifying: "user asks to record an idea<br/>file as ideas/{topic}.md"
      Clarifying --> Clarifying: "open questions remain<br/>keep asking the user"
      Clarifying --> Clarified: "scenario + idea self-consistent<br/>feasibility assessed against code"
      Clarified --> Implementing: "promoted to a feature<br/>create specs feature dir and build"
      Clarified --> WontDo: "dropped after re-evaluation"
      Implementing --> Done: "associated feature shipped<br/>backfill Section 6, rename with --done suffix"
      Done --> [*]
      WontDo --> [*]
  ```

  - **Completion transition**: when the idea is actually landed by some feature, go back to this entry and backfill the §6 "Completion backfill" section (**related landing feature** + implementation summary + differences from the original idea), rename the **file from `{topic}.md` to `{topic}--done.md`**, change the top Status to `done`, and add the Done date (if dropped, change to `won't-do`, filename without `--done`)

### 3.1 Big-feature splitting mode

**When triggered**: a feature's change surface is too large (meets the `fibo-brainstorming` Step 0 splitting signal) and the user chose "split" in Step 0.

**Structural rules**:

- The big-feature directory `specs/<epic>/` has `spec.md` + `design.md` + `test.md` + sub-feature directories; `plan.md` / `diff.md` are **forbidden** (task- and hunk-level artifacts sink into sub-features)
- The big feature's `design.md` **must contain** the fixed section `## Sub-feature splitting` (containing the sub-feature list, dependency order, total AC ↔ sub-feature mapping table, status table) — this is the hard marker for the skill to recognize a big-feature splitting directory
- Sub-feature directories **must be nested** inside the big-feature directory (`specs/<epic>/<sub-feature>/`), not laid flat in the `specs/` root
- Epic `test.md` maps every master AC to a master TC whose disposition is either `delegated: <sub-feature>/TC-NN` or `epic-verification-only`, and owns cross-sub-feature integration/E2E evidence without inventing root tasks
- The sub-feature quintet rules are identical to an ordinary feature; the sub-spec's AC is renumbered from `AC-01`, and the body notes the corresponding total AC (e.g. `↑ EPIC AC-02`)
- Before the splitting design/test artifacts are persisted they must satisfy: **each total AC maps to at least 1 sub-feature and at least 1 TC** (100% coverage, enforced by `fibo-writing-plan` Epic mode)
- The epic status table uses `[×]` not started / `[→]` in progress / `[√]` sub-feature Verify PASS / `[!]` blocked or failed / `[↷]` skipped or waived; only `[√]` counts toward verified completion

**Full-chain flow**:

```mermaid
flowchart TD
  detect_signal_001["brainstorming Step 0<br/>hits the splitting signal + user chose split"] --> epic_spec_002["Full mode produces the epic spec draft<br/>persisted as specs/&lt;epic&gt;/spec.md after sign-off"]
  epic_spec_002 --> epic_design_003["fibo-writing-plan Epic mode<br/>produces splitting design.md + epic test.md, not plan.md"]
  epic_design_003 --> sub_loop_004["Per dependency order, each sub-feature one by one:<br/>brainstorming sub-spec sign-off →<br/>design/test/plan → TDD + Verify → recording-diff"]
  sub_loop_004 --> status_write_005["After each sub-feature completes<br/>write back the big-feature design.md status table"]
  status_write_005 -->|still have unfinished sub-features| sub_loop_004
  status_write_005 -->|all sub-features verified PASS| epic_verify_006["Run epic test.md<br/>cross-feature integration/E2E gates"]
  epic_verify_006 -->|PASS| epic_wrap_up_007["Review the epic owner’s remaining contribution"]
  epic_verify_006 -->|FAIL| epic_recovery_008["Return to the affected sub-feature<br/>planning/execution pipeline"]
  epic_recovery_008 -->|After repair| epic_verify_006
  epic_verify_006 -->|Explicit WAIVED| epic_waiver_009["Record incomplete epic outcome<br/>do not claim completion"]
  status_write_005 -->|No unfinished item, but skip / waiver exists| epic_waiver_009
```

After epic verification passes, apply the [development commit rules](commit-sync.md#11-decide-at-development-wrap-up) once for the epic owner’s remaining edits. Independent agents apply the same rules when their own verified assignments finish. Their commits do not establish epic PASS.

**Recognition rule** (the skill judges "this is a big-feature splitting directory"): the directory has `test.md`, has no `plan.md`, and `design.md` contains `## Sub-feature splitting`; only when all are met is it handled as a big-feature split.

### 3.2 Architecture authoring & delivery check

Follow these authoring boundaries and run the delivery check before completing a task that creates or updates a document under `.fibo/docs/architecture/`, including documentation-only work.

**Authoring boundaries (narrative + progressive disclosure)**:
- Use `references/architecture.template.md` rather than single-feature `references/design.template.md`. Stay at C4 Context/Container/Component level with a clear narrative thread and one-place explanations (do not repeat the same mechanism across separate constraint, option, exception, and verification tables).
- Keep `architecture/*.md` focused on system boundaries, key trade-offs (with costs/prerequisites), building blocks, end-to-end core flows, and milestone phasing. Phrase target scope version-agnostically (e.g., current milestone / target phase / later evolution) instead of hardcoding a fixed version label like `V1`.
- When an agreed system requirement drives a design choice, summarize it where the choice is explained and link to its document and requirement ID.
- Route detail out to the right quadrant: full `Why-not` rationale → `.fibo/docs/decisions/`; per-feature AC, detailed API schemas, file lists, and test-case checklists → `.fibo/docs/specs/<feature>/`; deferred engineering tasks → `.fibo/docs/backlog/`.

**Delivery check (ADR coverage & links)**:
A major architecture decision sets or changes a core system boundary or affects multiple features. Examples include the source of truth for stored data, deployment topology, shared service interfaces, and recovery guarantees.

1. **Identify decisions in scope.** Check major decisions added, changed, or confirmed in the current task, plus any decisions the user asked to backfill. An editorial update needs no new ADR. Treat choices still under discussion as proposals.
2. **Check ADR coverage.** For each confirmed decision, reuse the matching accepted ADR or mark a matching proposed ADR as accepted. If the record is missing, create it in `.fibo/docs/decisions/` from `references/adr.template.md` and record the rejected alternatives and reasons in `Why-not`. When a confirmed choice supersedes an accepted decision, record the new choice in a separate ADR and mark the prior ADR as `superseded by ADR-NNNN`. Preserve the prior decision and rationale.
3. **Verify references.** Link the affected architecture section or decision index to the applicable ADR. Link each new ADR back to the architecture document from its Related section. Verify the targets using the document reference conventions in `markdown.md` §4.
4. **Report the outcome.** List the ADRs created, accepted, reused, or superseded, or state that the change needed no ADR work. If scope prevents recording or linking an in-scope confirmed decision, identify the missing record or link and the reason.

```mermaid
flowchart TD
  architecture_update_001["Create or update an architecture document"] --> major_decision_002{"Confirmed major decision in scope?"}
  major_decision_002 -->|No| report_outcome_003["Report the delivery check outcome"]
  major_decision_002 -->|Yes| existing_adr_004{"Matching ADR exists?"}
  existing_adr_004 -->|Yes| reuse_record_005["Reuse the accepted ADR or accept the matching proposal"]
  existing_adr_004 -->|No| create_record_006["Create the ADR"]
  reuse_record_005 --> check_references_007["Mark superseded decisions and verify references"]
  create_record_006 --> check_references_007
  check_references_007 --> report_outcome_003
```

### 3.3 System requirements analysis, authoring & review

Use `references/requirements.template.md` when defining what a product or system must achieve across features. For a review, identify each gap by requirement ID or section and explain which decision or acceptance check it affects.

```mermaid
flowchart LR
  stakeholder_scenarios_001["Stakeholder goals and scenarios"] --> system_requirements_002["Observable system requirements"]
  system_requirements_002 --> architecture_drivers_003["Architecture drivers"]
  system_requirements_002 --> feature_criteria_004["Feature acceptance criteria"]
  system_requirements_002 --> system_verification_005["System verification"]
```

1. **Establish the need.** Name the people and calling systems, the problem they face, and the intended outcomes. Use a few end-to-end scenarios with an actor, a situation, and an observable result. Ground commitments in user decisions or agreed documents. Existing architecture and code can establish current behavior and constraints to investigate. Clarify material trade-offs with the user or record the decision still needed.
2. **Draw the system boundary.** Describe what this system owns, what external actors or systems supply, and what the current milestone covers or defers. Record the source of mandated constraints. Treat implementation choices as architecture or ADR material, except where an agreed technical constraint is itself a requirement.
3. **Write verifiable requirements.** Give each independent requirement a stable ID such as `REQ-01`, a source or rationale, a priority, and a verification criterion. For a quality requirement, state the operating conditions, the trigger, and the required outcome. For quantitative targets, record the workload or environment, units, and threshold. Use agreed targets or recorded evidence for thresholds.
4. **Define milestone acceptance.** State a coherent end-to-end outcome for the current milestone and how to check it. Record assumptions and unresolved decisions with their impact and how to resolve them.

**Human and AI maintenance**

- Read the current document and relevant sources before editing, and preserve concurrent edits. Use plain Markdown with one statement per stable requirement ID and consistent domain terms. Cite the document and IDs from architecture, feature or Epic specs, and verification where they apply.
- Preserve IDs across edits. When retiring or splitting a referenced requirement, record its disposition and any successor IDs so existing references can be reconciled.
- Treat agreed wording as the current contract. Capture unsettled changes as proposals with the reason and affected requirement IDs. When the intent is agreed, make a focused edit to the requirement and its verification criterion. Check linked design, acceptance criteria, and verification for impact. Update affected artifacts in scope and surface any discrepancies that require a decision.

**Review before delivery**

- A reader can tell whose problem is being solved, where system responsibility ends, and which outcomes belong to the current milestone.
- A reviewer can verify each commitment at the system boundary. Relevant degraded or failure conditions have an explicit expected outcome. Broad quality labels are backed by a scenario and a pass criterion.
- Each commitment traces to a stakeholder need, scenario, or mandated constraint. Check related requirements together for conflicting conditions, priorities, or guarantees. Follow existing downstream links to confirm what covers the commitment.

**Example**. When the service restarts after an unexpected process exit with storage intact, it shall return the last acknowledged update to an authorized reader, provided that no later update was attempted on the same record. To verify, write a value, wait for acknowledgement, terminate the process, restart it, and read the value back.

The structure draws on req42 and SEBoK. The maintenance and review guidance draws on OpenSpec and Kiro. [req42 overview](https://req42.de/en/req42-at-a-glance), [SEBoK system requirements](https://sebokwiki.org/wiki/System_Requirements_Definition), [OpenSpec collaboration](https://github.com/Fission-AI/OpenSpec/blob/main/docs/editing-changes.md), [Kiro requirements analysis](https://kiro.dev/docs/specs/analyze-requirements/).

---

## 4. Naming conventions

| Type | Naming | Example |
| --- | --- | --- |
| System requirements | `requirements/{system}.md`, hyphen-lowercase English | `requirements/agent-memory.md` |
| feature directory | hyphen-lowercase English | `specs/auth-login/`, `specs/file-tree-undo/` |
| big-feature directory | hyphen-lowercase English, no special prefix (distinguished by the §3.1 recognition rule) | `specs/workspace-refactor/` |
| sub-feature directory | nested inside the big-feature directory, hyphen-lowercase English | `specs/workspace-refactor/panel-layout/` |
| feature fixed files | fixed `spec.md` / `design.md` / `test.md` / `plan.md` / `diff.md`; complex-design sub-files fixed `arch.md` / `data-model.md` / `api.md` / `state-machine.md` | — |
| ADR | `{NNNN}-{slug}.md`, 4-digit sequence + hyphen-lowercase English | `0001-use-vue3-composition.md` |
| Report (single file) | fixed `{YYYY-MM-DD}-{topic}.md` (date prefix + topic), the `{topic}-{YYYYMM}.md` form is **forbidden** | `2026-05-20-bundle-size.md` |
| Report (multi-file subdirectory) | `reports/{investigation-name}/` hyphen-lowercase English, **directory name without date**; inside there is **only one `README.md`** as directory navigation (list files + a summary of each), the rest are all topic-named report files (no date prefix needed) | `reports/auth-audit/` (containing `README.md` + topic reports like `findings.md` / `recommendations.md`) |
| Backlog TODO (to be completed) | `{topic}.md`, **only the topic in hyphen-lowercase English, no date** | `offline-sync.md` |
| Backlog TODO (completed) | append `--done` to the original name, otherwise unchanged | `offline-sync--done.md` |
| Ideas idea (to be landed) | `{topic}.md`, naming rule same as backlog (**only the topic in hyphen-lowercase English, no date**) | `inline-diff-preview.md` |
| Ideas idea (landed) | append `--done` to the original name, otherwise unchanged | `inline-diff-preview--done.md` |
| Global architecture | hyphen-lowercase English | `system-overview.md`, `module-dependency.md` |

---

## 5. Templates (skill reference)

The template for each document type is maintained by the corresponding skill; when creating a document, **read the matching template or prompt reference first** before filling in content:

- **System requirements** (`requirements/{system}.md`) → `references/requirements.template.md`
- **Feature spec** → `references/spec.template.md`
- **Global architecture** (`architecture/*.md`) → `references/architecture.template.md`
- **Feature design doc** (`specs/<feature>/design.md` and `design/*.md`) → `references/design.template.md`
- **Test & verification contract** → the `fibo-testing` resource `references/test.template.md`
- **ADR** → `references/adr.template.md`
- **Report** → no fixed template; organize the body freely per the user's needs, but you must read `references/tagRule.prompt.md` as the code / document / graph reference prompt
- **Backlog TODO** → `references/backlog.template.md`; the related-anchors part reuses the code / document / graph tag rules of `references/tagRule.prompt.md`
- **Ideas idea** → `references/ideas.template.md`; persisted only when the user explicitly asks, and persisting is a clarification activity (repeated questioning + reading code to assess feasibility), related anchors reuse `references/tagRule.prompt.md`
- **Diff record** → the `fibo-recording-diff` resource `references/diff.template.md`

The templates already have built in:
- Path conventions + examples of code / document jump tags (see `markdown.md`)
- The `name / update-time / description` meta-info block placeholder (see `sync.md` §2.2)
- The required fields of each type (e.g. ADR's Why-not, spec's AC + implementation anchor, report's findings + recommendations)

---
name: .fibo/docs/ document system conventions

update-time: 2026-12-14 17:27

description: The .fibo/docs system with system requirements, architecture, the five feature artifacts, epic verification, and document lifecycle rules

---
