---
name: fibo-testing
description: Plan and maintain test.md after spec.md is signed, covering AC↔TC traceability, mirrored src→test paths, test levels, TDD modes and final verification gates. Also run real verification and record evidence after fibo-executing-plan finishes its tasks. Use for new features, behavior changes, regression fixes and characterization refactoring. Does not modify production or test code or perform Git writes.
---

# Fibo testing and verification skill

> This skill defines `test.md` as HOW TO PROVE: it connects the intended behavior in `spec.md` to testable interfaces in `design.md`, tasks in `plan.md` and real automated tests.
> Scope: SDD features with an existing signed spec. Ad hoc bugfixes or exploratory work without a spec are not required to create the five feature artifacts.

## Operating modes

| Mode | Trigger | Input | Output |
| --- | --- | --- | --- |
| Shape-A | `spec.md` is signed; `design.md` is not finalized | spec + repository test conventions | Black-box acceptance model: AC↔TC, positive/negative/boundary examples and verification methods |
| Shape-B | The `design.md` draft is complete; `plan.md` does not yet exist | spec + design + Shape-A draft | Executable test contract: levels, files, data, environment, commands and TDD modes |
| Verify | `fibo-executing-plan` has executed its tasks | spec + design + test + plan + current working tree | Latest real results, failures/waivers and final-gate status |

`fibo-writing-plan` invokes Shape-A and Shape-B serially in memory. Write `test.md` together with `design.md` and `plan.md` only after all hard checks pass. Do not leave an unfinished `test.md` in the feature directory.

Use `references/test.template.md` when generating the document. Planning and epic orchestration follow `fibo-writing-plan`; execution and repair follow `fibo-executing-plan`; document lifecycle and sync follow `fibo-conventions`.

## Core principles

1. **Intended behavior comes from the signed spec**: never rewrite a test oracle to match current code.
2. **Tests influence design before tasks**: form black-box examples first, let the design provide test seams, then reference TC from the plan.
3. **Automate behavior verification by default**: executable behavior uses `test`; justify why automation is not reasonable when choosing `analysis`, `inspection` or `demonstration`.
4. **Treat AC, risk and critical-branch coverage as hard constraints**: apply a coverage threshold only when the project already requires it or an AC explicitly specifies it.
5. **RED must be trustworthy**: failure must come from missing target behavior or the reproduced defect. Environment, dependency, syntax or unrelated compilation failures do not count as RED.
6. **The verifier does not repair implementation**: Verify runs commands, judges results and records evidence; return repairs to `fibo-executing-plan`.
7. **Maintain one command source**: RED / BASELINE / TARGET commands live in test.md §5. plan.md references those rows instead of maintaining another command set.
8. **New test sources mirror `src/`**: use the nearest project root owning the target `src/`. Its sibling `test/` preserves the directories after the `src/` prefix; for example, `src/a/c` maps to `test/a/c`.

## Lifecycle

```mermaid
flowchart TD
  signed_spec_001["Signed spec.md"] --> shape_acceptance_002["Shape-A<br/>Form AC↔TC and black-box examples"]
  shape_acceptance_002 --> testable_design_003["Design testable interfaces and observation points"]
  testable_design_003 --> shape_realization_004["Shape-B<br/>Complete test levels, files and commands"]
  shape_realization_004 --> executable_plan_005["plan.md references TC and TDD modes"]
  executable_plan_005 --> tdd_execution_006["RED / BASELINE → GREEN → REFACTOR"]
  tdd_execution_006 --> final_verification_007["Verify<br/>Targeted tests + regression + static gates"]
  final_verification_007 -->|PASS| diff_recording_008["Enter fibo-recording-diff"]
  final_verification_007 -->|FAIL| execution_repair_009["Return to executing-plan for repair"]
  final_verification_007 -->|Explicit user waiver| waived_completion_010["Record waiver<br/>Report an incomplete outcome"]
```

## Shape modes

### Shape-A: derive the acceptance model from requirements

1. Extract `SPEC_AC`; create at least one `TC-NN` for every AC.
2. Give each TC preconditions, an action, a decidable expected result and applicable negative, boundary, exception or adverse conditions.
3. Select a verification method for every TC: `test | analysis | inspection | demonstration`.
4. For nonfunctional AC such as security, performance or compatibility, specify measurable thresholds, loads/samples and decision criteria.
5. Define externally observable outcomes at this stage; do not guess functions, files or mocks.
6. If an AC has no unambiguous oracle or examples expose conflicting AC, stop Shape and return to `fibo-brainstorming` for revision and renewed sign-off. Do not invent requirement intent.

Verification methods:

| Method | Suitable evidence | Required detail |
| --- | --- | --- |
| `test` | Executable behavior, error paths and interface contracts | Repeatable execution with a self-checking result; the default for executable behavior |
| `analysis` | Performance models, static properties or constraints difficult to execute directly | Inputs, calculations and decision thresholds |
| `inspection` | Documents, configuration or generated-artifact structure | Inspection criteria; cannot replace an applicable automated behavior test |
| `demonstration` | Visual behavior or manual interaction | Steps, expected observations and the reason automation is not reasonable |

### Shape-B: derive an executable contract from the design

1. Choose the lowest-cost level sufficient to prove each TC: unit / component / contract / integration / e2e.
2. Specify test files, fixtures/data, dependency isolation, environment and exact commands. Each test artifact declares origin `new` / `existing` and access `modify`, `read-only` or `none`.
   - For every `new` test source, locate the nearest project root owning the target `src/`; record both the production source and derived test path. `src/<relative-directory>/<source-file>` maps to test directory `test/<relative-directory>/`. Follow that project's runner conventions for filenames and suffixes.
   - If the project root has no `test/`, the corresponding task creates it within its writable boundary. Do not substitute `tests/`, a source-adjacent `__tests__/` or another directory.
   - Shared fixtures/helpers without one production-source mapping still belong under that project's `test/`. Record the `shared-support` reason and chosen subdirectory in test.md.
   - Reference `existing` tests at their real repository paths. This flow does not migrate historical layouts; new files must not inherit historical deviations.
3. Assign a TDD mode to TC entering production-code tasks:
   - `new-behavior`: establish RED first;
   - `regression`: reproduce the defect reliably as RED first;
   - `characterization`: establish BASELINE GREEN and preserve it through refactoring;
   - `reuse-existing`: reference existing automated tests and their baseline evidence;
   - `exempt`: only for tasks without executable behavior or where reasonable automation is unavailable; explain the reason.
4. Define final gates: targeted tests, feature/module regression, lint/typecheck/build and security/performance checks required by AC.
5. Epic root test.md does not invent tasks. Each master TC is either `delegated: <sub-feature>/TC-NN`, with the child owning its TDD mode and task, or `epic-verification-only`, executed at the cross-feature final gate.

### Hard checks before writing

- `TEST_AC = SPEC_AC`: no omitted AC or out-of-scope references.
- Every behavior AC has at least one automated TC; exceptions require a reason and alternate verification.
- Error, forbidden-behavior or exception-path AC have at least one negative TC.
- All TC IDs are unique, and the plan references only existing TC.
- Every TC requiring new/modified tests or implementation maps to at least one task. TC that only reuse existing evidence or run at the final gate may use `verification-only`, with a reason. Epic master TC may use an explicit `delegated` mapping instead of a local task.
- Ordinary-feature `verification-only` exempts only that TC's task mapping, not its AC's plan coverage. `PLAN_AC` must still cover all `SPEC_AC`.
- Every `prod-code` task references TC, TDD mode and the test.md §5 contract row. Do not maintain another RED/GREEN command set in plan.md.
- Every concrete test artifact declares origin `new` or `existing`; `none` has neither path nor origin. Missing origin is a hard failure because the mirror rule cannot be judged.
- Test artifacts marked `modify` are inside the corresponding task's writable involved-files boundary. Do not mark `read-only` artifacts writable merely for traceability.
- Every `new` test source declares its target production source and passes the mirror check: `src/<relative-path>` under the nearest project root maps to sibling `test/<relative-path>`. Runner suffixes may vary; intermediate directories must stay unchanged.
- New shared fixtures/helpers without one source mapping declare `shared-support` and remain under the same project's `test/`. Runtime coverage, screenshots and reports are outside this test-source path contract.
- `grep`, `ls`, file existence or build success alone cannot prove behavior AC.

If any hard check fails, write none of `design.md`, `test.md` or `plan.md`; return to planning for correction.

## Execution states and TDD decisions

TC states are fixed:

- `[×] planned`
- `[R] red-confirmed`
- `[B] baseline-green`
- `[G] targeted-green`
- `[V] alternate-verified`
- `[√] final-passed`
- `[!] failed`
- `[↷] waived`

`new-behavior` and `regression` first create or select a targeted test and observe RED for the expected reason. An existing test may remain read-only; do not rewrite it for formality. `characterization` and `reuse-existing` record BASELINE GREEN instead of manufacturing RED. If the target behavior already exists or a regression cannot be reproduced, stop and return to planning/clarification; never weaken the oracle to force RED. Automated tasks require `[G]`; `exempt` requires the agreed alternate proof and `[V]`; feature completion requires `[√]`.

## Verify mode

Execute the commands/steps in the order defined by `test.md`:

1. All targeted tests for this change.
2. Feature/module regression suites.
3. Static gates such as lint / typecheck / build.
4. Integration, E2E, security and performance checks required by risk or AC.

Result rules:

- Before execution, compare current commands and the revision under verification with old evidence. Changes affecting the oracle, commands or implementation invalidate old PASS; first return affected states to pending verification.
- All pass: update applicable TC to `[√] final-passed`, record the latest evidence and return `PASS`.
- Any failure: mark affected TC `[!]`, retain the command and failure summary and return `FAIL`. Do not modify code or tests.
- Use `[↷]` only when the user explicitly accepts the risk. Record scope, reason, impact and the approval statement; return `WAIVED`.
- A flaky rerun cannot directly become PASS. Record flakiness first, then diagnose the cause or obtain an explicit user waiver.
- For analysis / inspection / demonstration, record inputs, steps, artifacts/observer and the decision. A demonstration the agent cannot observe requires an explicit result from its executor; the agent cannot invent PASS.
- Keep only the latest valid evidence snapshot and still-valid failures/waivers. Identify the verified commit, or a working-tree/environment snapshot when Git is unavailable. Keep full logs in the test tool or CI artifact.

Only `PASS` permits the ending `Implementation complete ✓` and entry into `fibo-recording-diff`. `WAIVED` may proceed to diff recording with a "verification waiver" outcome; never claim complete verification.

## Truth-source boundaries

| Information | Truth source | Permitted automatic sync |
| --- | --- | --- |
| Intended behavior and oracle | Signed `spec.md` | Never silently rewrite from code; behavior changes return to brainstorming |
| Architecture and test seams | `design.md` that passed planning gates | Correct factual paths/interfaces; design-direction changes require replanning |
| New test-source directories | This skill's `src/` → `test/` mirror contract | Do not legitimize an incorrect path through reverse sync; return to planning/execution for repair |
| Existing test paths, commands and environment | Current repository and configuration | Correct from repository facts; do not migrate historical tests or relax the mirror rule for new tests |
| Whether verification passed | Latest real execution | Update only from actual results |

## Forbidden actions

- ❌ Shape modes must not write production/test code or run tests.
- ❌ Verify mode must not change tests to fit current implementation.
- ❌ Do not record unrelated failures as RED or treat a successful flaky rerun as stable verification.
- ❌ Do not replace AC↔TC traceability with a universal coverage threshold.
- ❌ Do not place new test sources in `tests/`, `src/**/__tests__/`, beside source files or at paths that do not mirror the `src/` directories.
- ❌ Do not run `git add`, `git commit` or `git push`.

---
name: Fibo testing and verification skill

update-time: 2026-11-17 16:47

description: Maintains test.md between planning and execution with AC↔TC traceability, mirrored src→test paths, trustworthy TDD and final verification gates

---
