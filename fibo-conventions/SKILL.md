---
name: fibo-conventions
description: Use when analyzing, writing, or reviewing project-level system requirements, writing or modifying project Markdown, adding or changing code, wrapping up development and deciding whether to commit, or handling an explicit commit or doc sync request. Covers the .fibo/docs/ document system, architecture and ADR checks, Mermaid and jump tags, mirrored src→test layout, selective spec/design/test code anchors, typed truth-source reverse sync, and explicit sync baselines. The full rules live in references/conventions/*.md and references/anti-patterns.md.
---

# Fibo Project Collaboration Conventions (Entry)

> This file is the **L0 entry / dispatcher**. The full rules are split by chapter under `references/conventions/`, and the anti-patterns are collected in `references/anti-patterns.md`.
> After reading this file the model can pinpoint which sub-document to read, **avoiding loading 1000+ lines every time**.

## Related skills

- **The pre-stage of a new feature / new spec** → use the `fibo-brainstorming` skill (do not jump straight into this skill)
- **Test planning and final verification** → use `fibo-testing` (generates / maintains `.fibo/docs/specs/<feature>/test.md`)
- **Hunk-level diff records after implementation and final verification are done** → use `fibo-recording-diff` (generates `.fibo/docs/specs/<feature>/diff.md`)

---

## L0 one-screen quick reference (look up "which file to read" by scenario)

| What I am about to do | Must-read sub-document | Key rule in one sentence |
| --- | --- | --- |
| Write / modify any MD document | `references/conventions/markdown.md` | The end must carry `name/update-time/description`; leave one blank line below each of the three meta-info fields; key logic must use Mermaid; paths are relative and do not start with `/` |
| Write / modify any code | `references/conventions/code.md` | New test sources mirror the nearest project-root `src/` tree under sibling `test/`; semantic naming; comments state WHY; changing code syncs comments |
| Task wrap-up when this round touched code | `references/conventions/sync.md` | Use typed truth sources: signed spec for intended behavior, code/config for implementation facts, real runs for evidence; the spec/design/test/plan/diff quintet sync together |
| Finish development or handle an explicit commit / doc sync | `references/conventions/commit-sync.md` | Isolate this session’s verified edits for local commits. Use the committed baseline for explicit doc sync |
| Analyze, write, or review project-level system requirements | `references/conventions/docs-system.md` §3.3 + `references/requirements.template.md` | Define who the system serves, its scope, observable commitments, and how to verify them |
| Create or update a document under `.fibo/docs/architecture/` | `references/conventions/docs-system.md` §3.2 + `references/architecture.template.md` | Follow narrative progressive-disclosure structure (`architecture.template.md`), route specs/ADRs/backlog out, and check ADR coverage and links |
| Create any file under `.fibo/docs/` | `references/conventions/docs-system.md` + the matching template / skill | Route by scope and lifecycle across requirements, specs, architecture, decisions, reports, backlog, and ideas |
| Touch `.fibo/library/` storage (reference library / favorites / index.json) | `references/conventions/library-storage.md` | library layout; Mirror pointer vs Content copy; index.json read/write lifecycle; position must be `.fibo/`-relative |
| Conflict between docs / doc-code mismatch | `references/conventions/sync.md` §5 | Read actual facts; implementation paths follow code, test results follow runs, but signed AC / test oracle are not rewritten to match a suspected nonconforming implementation |
| Self-check / Code review | `references/anti-patterns.md` | Walk the table by number, AP-MD-* / AP-CD-* / AP-SY-* / AP-CS-* / AP-DS-* |

---

## Chapter dispatch diagram

```mermaid
flowchart TD
  conventions_start_001["Need to follow conventions"] --> activity_choice_002{"What am I doing?"}
  activity_choice_002 -->|Write MD| markdown_rules_003["markdown.md<br/>meta-info + Mermaid + paths + jump tags"]
  activity_choice_002 -->|Write code| code_rules_004["code.md<br/>naming + comments + reference files"]
  activity_choice_002 -->|Wrap up code changes| sync_rules_005["sync.md<br/>typed truth + reverse sync"]
  activity_choice_002 -->|Development commit decision or explicit commit / sync| commit_rules_006["commit-sync.md<br/>config.md + task commit or explicit doc sync"]
  activity_choice_002 -->|Create .fibo/docs/ file| docs_rules_007["docs-system.md<br/>document types + naming + templates"]
  activity_choice_002 -->|Create or update architecture| architecture_rules_008["docs-system.md §3.2<br/>architecture delivery check"]
  activity_choice_002 -->|Shape / Verify test.md| testing_skill_009["fibo-testing<br/>AC↔TC + evidence gates"]
  activity_choice_002 -->|Touch .fibo/library/ storage| library_rules_010["library-storage.md<br/>layout + Mirror/Content + index.json"]
  activity_choice_002 -->|Analyze or review system requirements| requirements_rules_011["docs-system.md §3.3<br/>system requirements + review"]
  markdown_rules_003 & code_rules_004 & sync_rules_005 & commit_rules_006 & docs_rules_007 & architecture_rules_008 & testing_skill_009 & library_rules_010 & requirements_rules_011 --> anti_pattern_check_012["Final pass over anti-patterns.md"]
  anti_pattern_check_012 --> conventions_done_013["Done"]
```

---

## Mandatory checks

### 1. Obtain system time across OSes (one-liner)

Whenever you need to write `update-time` / `lastSyncTime`, you **must actually run the command** to obtain the system time; **writing from memory is forbidden**.

```
bash          : date "+%Y-%m-%d %H:%M"
PowerShell    : Get-Date -Format "yyyy-MM-dd HH:mm"
any-OS fallback  : python -c "import datetime; print(datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))"
```

The format is exactly `YYYY-MM-DD HH:mm` (24-hour, no seconds, no timezone). See `references/conventions/sync.md` §2.3 for details.

### 2. Architecture authoring & delivery check

Before delivering any change to a document under `.fibo/docs/architecture/`, follow `references/architecture.template.md` and run `references/conventions/docs-system.md` §3.2. This check also applies when the task only changes documentation.

### 3. Code change wrap-up self-check

When the task changes code, follow the flow diagram in `references/conventions/sync.md` §3 and give a **design-doc sync report** in the §4 format (Updated / Not-updated / No-update-needed). If the code change corresponds to `.fibo/docs/specs/<feature>/`, the `spec.md` / `design.md` / `test.md` / `plan.md` / `diff.md` quintet participate equally. Test evidence comes from `fibo-testing`, and `diff.md` comes from a real diff via `fibo-recording-diff`.

### 4. Anti-pattern quick check (must scan before finishing)

Finished MD → scan `AP-MD-*`; finished code → scan `AP-CD-*`; wrap-up → scan `AP-SY-*`; commit / sync → scan `AP-CS-*`; created a `.fibo/docs/` file → scan `AP-DS-*`. File: `references/anti-patterns.md`.

### 5. Capture edits before writing and decide at wrap-up

Before editing in Git, record the starting HEAD, index and working state of affected paths. Retain this session's exact patches or per-edit before/after copies for shared files. Each agent in each harness verifies and commits its own contribution, even on a shared feature.

Follow [the isolation procedure](references/conventions/commit-sync.md#12-isolate-and-review-this-sessions-edits) before recording `diff.md`. Always try to separate mixed hunks. After verification and reverse sync, read [config.md](config.md) and follow [the development commit rules](references/conventions/commit-sync.md#11-decide-at-development-wrap-up) with the final reviewed diff.

---

## File manifest (this skill's references/)

> Not a plain directory tree — each item labels **when to read / main content / key output**, so the agent can precisely locate a single file and avoid loading everything.

### `SKILL.md` (the file you are reading)
- **Role**: route the task to its references and delivery checks.
- **What it does not hold**: the concrete rule text (in `references/conventions/*.md`), the anti-patterns (in `references/anti-patterns.md`).
- **Maintenance principle**: keep it ≤ 200 lines; new rules go into sub-documents rather than here.

### `references/conventions/` (rule text, split by scenario into files)

Read the references for every activity that applies to the current task.

| File | When to read (trigger scenario) | Topics in the file | Key output / side effect |
| --- | --- | --- | --- |
| `markdown.md` | Write / modify any `.md` document (incl. README / spec / design / reports) | The three-field meta-info block and spacing, Mermaid, complete relative navigation targets, standalone cards and compact code/text/graph tags (§2.1), ordinary `.md` vs analysis target rules, table/list conventions | A compliant MD; agent self-checks against `AP-MD-*` |
| `code.md` | Write / modify any source code (incl. tests, naming, comments, doc references) | New-test `src/` → `test/` mirror, semantic naming, comments state WHY, §4 selective spec/design/test anchor format, K1-K8 checklist | Compliant code/test placement + necessary `spec:` / `design:` / `test:` anchors; agent self-checks against `AP-CD-*` |
| `sync.md` | Task wrap-up when **this round touched code** (reverse-sync design docs) | Typed truth-source rules, spec/design/test/plan/diff quintet sync, real system `update-time`, and conflict adjudication without rewriting intended behavior to match bad code | A "Updated / Not-updated / No-update-needed" sync report; agent self-checks against `AP-SY-*` |
| `commit-sync.md` | Development wrap-up or an explicit commit or doc sync request | Development commit setting, scoped Git commits from real diffs, and committed-history doc sync using `.fibo/index.json` and the full 40-char `lastSyncHash` | Commit result or incremental doc sync report, with an `AP-CS-*` self-check |
| `docs-system.md` | Work on system requirements or architecture, or create or reorganize a file under `.fibo/docs/` | Document categories, naming, templates, architecture delivery (§3.2), and system requirements (§3.3) | Document scope and links are clear. Architecture verifies ADR coverage. System requirements identify observable outcomes and evidence |
| `library-storage.md` | Read / modify `.fibo/library/` storage (reference library references / favorites / index.json / content copies) | library storage layout, the two semantics Mirror pointer vs Content copy, index.json CRUD lifecycle, position must be `.fibo/`-relative, data formats (index item / mermaid.json / document.md) | Correct read/write or explanation of library storage using the bundled contract and verified target-workspace implementation facts |

### `scripts/`

- `agent-commit.py` previews selected edits and serializes local commits using private indexes. See `commit-sync.md` §1.
- `sync-helper.sh` and `sync-helper.ps1` handle explicit batch doc sync. See `commit-sync.md` §2–10.

### `references/anti-patterns.md` (anti-pattern gallery)
- **When to read**: **a final scan before finishing** any of the five scenarios above; walk the matching group by number prefix (`AP-MD-*` / `AP-CD-*` / `AP-SY-*` / `AP-CS-*` / `AP-DS-*`).
- **Structure**: each anti-pattern = number + one-line description + wrong example + fix direction, numbers are stable (do not reorder).
- **When not to read**: for a "read-and-understand" task (no change output) it can be skipped.

### `references/*.template.md` (landing templates, used together with `docs-system.md`)

When creating a document under `.fibo/docs/`, **copy the matching template** to start, do not write from scratch:

| Template | Used to create | Read together with |
| --- | --- | --- |
| `requirements.template.md` | `.fibo/docs/requirements/{system}.md` with goals, system scope, capabilities, quality requirements, and phase verification | `docs-system.md` §3.3 for analysis and review |
| `spec.template.md` | `.fibo/docs/specs/<feature>/spec.md` — feature spec (WHAT + AC, EARS phrasing) | Persisted after the `fibo-brainstorming` skill output |
| `architecture.template.md` | `.fibo/docs/architecture/{topic}.md` — cross-feature global architecture (narrative context, trade-offs, building blocks, core flows, milestone phasing) | `docs-system.md` §3.2 for authoring boundaries and ADR delivery checks |
| `design.template.md` | `.fibo/docs/specs/<feature>/design.md` — feature design doc (HOW, each decision ↔ AC) | Persisted after the `fibo-writing-plan` skill output |
| `../fibo-testing/references/test.template.md` | `.fibo/docs/specs/<feature>/test.md` — test and verification contract (HOW TO PROVE, AC ↔ TC + TDD + evidence) | Persisted by `fibo-writing-plan` through `fibo-testing` Shape, refreshed by Verify |
| `adr.template.md` | `.fibo/docs/decisions/{NNNN}-{slug}.md` — Architecture Decision Record | `docs-system.md` §3.2 for delivery checks and §4 for filenames |
| `backlog.template.md` | `.fibo/docs/backlog/{topic}.md` (filename without date) — deliberately deferred leftover TODO (value + deferral reason + prerequisites + related anchors; renamed `--done` on completion, backfilling the landing feature) | `docs-system.md` §backlog section; related anchors reuse `tagRule.prompt.md` |
| `ideas.template.md` | `.fibo/docs/ideas/{topic}.md` (filename without date) — the user's brainwaves (scenario + idea + feasibility assessment + clarification log; persisted only when the user explicitly asks, and persisting means a clarification loop + reading code to assess feasibility; renamed `--done` after the related feature lands) | `docs-system.md` §ideas section; related anchors reuse `tagRule.prompt.md` |
| `tagRule.prompt.md` | The code / document / graph tag prompt for writing reports / codebase analysis reports | `docs-system.md` §reports section; reports have no fixed template, the body is organized freely per the user's needs, but reference and flow-diagram tags must follow this prompt |

The `test.md` template is maintained by `fibo-testing/references/test.template.md`; the `diff.md` template is maintained by `fibo-recording-diff/references/diff.template.md`. Both participate in sync with sibling `spec.md` / `design.md` / `plan.md`.

---

## Final reminder before entering a sub-document

- **Typed truth sources**: signed spec wins for intended behavior; current code/config wins for implementation paths and interface facts; actual test execution wins for PASS/FAIL evidence. A mismatch with the signed oracle is an implementation nonconformance, not permission to rewrite the oracle.
- **Sync-target whitelist**: reverse sync only touches MD the user mentioned in this session / AI-generated MD / the corresponding feature's `spec.md` / `design.md` / `test.md` / `plan.md` / `diff.md`; **do not scan "seemingly related" historical documents**
- **Do not invent states**: the sync report has only the three states "Updated / Not-updated / No-update-needed"
- **Do not silently paper over conflicts**: implementation-detail drift may be corrected from code facts; intended-behavior or oracle conflicts must be reported and routed through brainstorming / testing, not auto-rewritten

---
name: Fibo Collaboration Conventions Entry (L0 dispatcher)

update-time: 2026-12-14 17:27

description: Entry point for system requirements, project documents, code layout, and evidence-based synchronization

---
