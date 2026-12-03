# {Feature display name} test and verification contract

> **Purpose**: Explain how to prove every AC in `spec.md` and trace it through `design.md`, `plan.md`, automated tests and the latest verification evidence.
> **Location**: `.fibo/docs/specs/<feature-slug>/test.md`
> **Boundary**: Do not duplicate test source or full test logs, or rewrite expected behavior from the current implementation.

## 1. Scope and risks

- **Covered scope**: {Behaviors, modules and interfaces covered by this change}
- **Excluded scope**: {Explicit exclusions and reasons}
- **High-risk paths**: {Critical business, security, performance, compatibility or data risks}
- **Test-level strategy**: {Why this combination of unit / component / contract / integration / e2e is sufficient}

## 2. AC ↔ TC traceability matrix

| AC | TC | Verification method | Test level | Automated | Related task / disposition | Status |
| --- | --- | --- | --- | --- | --- | --- |
| AC-XX | TC-01 | test | unit | Yes | task-01 | [×] planned |
| AC-YY | TC-02 | demonstration | e2e | No: {Reason reasonable automation is unavailable} | task-02 | [×] planned |
| AC-YY | TC-03 | test | integration | Yes | verification-only: final regression gate | [×] planned |

Hard checks:

- `TEST_AC = SPEC_AC`, with coverage NN / NN = 100%.
- Every AC referenced by a TC exists; no out-of-scope references.
- Every behavior AC has at least one automated TC; exceptions record alternate verification and a reason.
- Error, forbidden-behavior and exception-path AC have negative TC.
- Every TC requiring new/modified tests or implementation maps to a task; `verification-only` is limited to existing evidence or the final gate.
- Every concrete test artifact declares origin `new` / `existing` and access `modify` / `read-only`; `none` has neither path nor origin.
- Every `new` test source declares its production source and mirrors `src/<relative-path>` into sibling `test/<relative-path>` under the nearest project root.

## 3. Test cases

### TC-01: {Observable behavior title} ↔ AC-XX

- **Preconditions / Given**: {State, data and dependencies}
- **Action / When**: {Triggering action}
- **Expected result / Then**: {Decidable output, state or side effect}
- **Negative, boundary or exception variants**: {Input boundaries, failure paths and adverse conditions}
- **Verification method**: test | analysis | inspection | demonstration
- **Test level**: unit | component | contract | integration | e2e
- **Automation target**: `test/a/c/Foo.test.ts`
- **TDD mode**: new-behavior | regression | characterization | reuse-existing | exempt
- **RED / BASELINE criteria**: {Expected failure reason, or baseline pass criteria for characterization/reused tests}

### TC-02: {Next behavior title} ↔ AC-YY

{Use the same structure.}

## 4. Test implementation strategy

### 4.1 Test files and seams

Derive each new test-source path from the nearest project root owning the production `src/`. `src/` and `test/` are siblings; preserve the directories after the `src/` prefix. Directory example: `src/a/c` → `test/a/c`. File example: `src/a/c/Foo.ts` → `test/a/c/Foo.test.ts`. `Foo.test.ts` illustrates runner naming; the actual suffix follows project conventions.

| TC | Production source / mapping reason | Test artifact | Origin | Action/access | Interface/seam under test | Isolation |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01 | `src/a/c/Foo.ts` | `test/a/c/Foo.test.ts` | new | modify | `{public contract}` | fake / stub / real dependency |
| TC-03 | `src/a/c/Bar.ts` | `test/a/c/Bar.spec.ts` | existing | read-only | `{existing contract}` | real dependency |
| TC-01 | shared-support: {Reason there is no single production-source mapping} | `test/fixtures/sample.json` | new | modify | `{shared fixture/helper}` | n/a |

Path boundaries: `new` test sources must not live in `tests/`, `src/**/__tests__/` or beside source files. Shared fixtures/helpers may lack a one-to-one source mapping but still belong under the same project root's `test/`. Historical `existing` tests retain their actual paths; this template does not migrate them. Runtime coverage, screenshots and reports are outside this test-source path contract.

### 4.2 Data, environment and dependencies

- **Fixtures / test data**: {Sources, construction and cleanup}
- **Environment**: {Runtime, services, databases, browsers or devices}
- **Dependency isolation**: {Mock/fake boundaries and public contracts that should remain real}
- **Determinism controls**: {Time, randomness, concurrency, network and related inputs}

## 5. TDD execution contract (command source of truth)

> plan.md references rows in this table; do not maintain another command set.

| Task / purpose | TC | Mode | Test-artifact access | RED / BASELINE command | Expected reason | TARGET / alternate verification command |
| --- | --- | --- | --- | --- | --- | --- |
| task-01 | TC-01 | new-behavior | `test/a/c/Foo.test.ts` (new, modify) | `{exact command}` | {Fails only because the behavior is not implemented} | `{exact command}` |
| task-02 | TC-02 | exempt | none | n/a: {Reason} | {Alternate-proof preconditions} | `{exact inspection/demonstration steps}` |
| verification-only | TC-03 | reuse-existing | `test/a/c/Bar.spec.ts` (existing, read-only) | `{exact baseline command}` | {Baseline for existing coverage} | `{exact final-gate command}` |

States are fixed: `[×] planned`, `[R] red-confirmed`, `[B] baseline-green`, `[G] targeted-green`, `[V] alternate-verified`, `[√] final-passed`, `[!] failed`, `[↷] waived`.

```mermaid
stateDiagram-v2
  state "Planned" as planned_001
  state "Red confirmed" as red_confirmed_002
  state "Baseline green" as baseline_green_003
  state "Targeted green" as targeted_green_004
  state "Alternate verified" as alternate_verified_005
  state "Final passed" as final_passed_006
  state "Failed" as failed_007
  state "Waived" as waived_008
  [*] --> planned_001
  planned_001 --> red_confirmed_002: new-behavior / regression
  planned_001 --> baseline_green_003: characterization / reuse-existing
  planned_001 --> alternate_verified_005: exempt proof passes
  red_confirmed_002 --> targeted_green_004: target behavior passes
  baseline_green_003 --> targeted_green_004: changed behavior remains green
  targeted_green_004 --> final_passed_006: final gates pass
  alternate_verified_005 --> final_passed_006: final gates pass
  planned_001 --> failed_007: command or contract fails
  red_confirmed_002 --> failed_007: implementation or gate fails
  targeted_green_004 --> failed_007: final gate fails
  alternate_verified_005 --> failed_007: final gate fails
  failed_007 --> waived_008: user explicitly accepts risk
  final_passed_006 --> [*]
  waived_008 --> [*]
```

### 5.1 Epic root contract variant (master test.md only)

The epic root has no plan.md; do not invent tasks. Each master TC uses one of these dispositions:

| Master TC | Disposition | Sub-feature evidence or cross-feature command | Status |
| --- | --- | --- | --- |
| TC-01 | delegated: `<sub-feature>/TC-02` | `.fibo/docs/specs/<epic>/<sub-feature>/test.md#TC-02` | [×] planned |
| TC-02 | epic-verification-only | `{exact integration/E2E command}` | [×] planned |

## 6. Final gates

| Order | Gate | Command / reference | Pass criteria | Requirement |
| --- | --- | --- | --- | --- |
| 1 | Targeted tests | Reuse TARGET commands for all relevant TC in §5 without copying | All TC for this change pass | Required |
| 2 | Feature/module regression | `{exact command}` | No new failures | Required |
| 3 | Lint / typecheck / build | `{exact command}` | Command exits with code 0 | By change type |
| 4 | Integration / E2E / security / performance | `{exact command}` | {Quantified AC threshold} | By risk/AC |

## 7. Latest verification evidence

| Time | Gate/TC | Command | Environment or revision | Result | Summary |
| --- | --- | --- | --- | --- | --- |
| {YYYY-MM-DD HH:mm} | TC-01 | `{exact command or documented steps}` | `{Commit; without Git, a working-tree/environment snapshot; for manual demonstration, identify the observer}` | PASS / FAIL | {Concise result without full logs} |

**Final status**: PLANNED | EXECUTING | PASS | FAIL | WAIVED

> Changes affecting the oracle, commands or implementation invalidate old PASS. Return affected TC to pending verification before verifying a new revision; do not reuse stale evidence.

## 8. Failures, flakiness and waivers

| Item | Type | Reason | Impact | Handling/approval |
| --- | --- | --- | --- | --- |
| {TC or gate} | failure / flaky / waiver | {Facts} | {Unproven behavior or risk} | {Repair action or explicit user approval statement} |

## 9. Related documents

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/specs/<feature-slug>/spec.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/specs/<feature-slug>/spec.md
        </a>
    </span>
</div>

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/specs/<feature-slug>/design.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/specs/<feature-slug>/design.md
        </a>
    </span>
</div>

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/specs/<feature-slug>/plan.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/specs/<feature-slug>/plan.md
        </a>
    </span>
</div>

<div style="display: flex; align-items: flex-end;">
    <span style="background-color: var(--tag-text-bg); margin: 8px 0 8px 14px; padding: 6px 12px; border-radius: 4px; border-left: 4px solid var(--tag-text-border); color: var(--tag-text-fg); font-size: 14px; font-weight: 500;">
        <a target="_self" href="#.fibo/docs/specs/<feature-slug>/diff.md?class=text" style="color: inherit; text-decoration: none;">
            Document: .fibo/docs/specs/<feature-slug>/diff.md
        </a>
    </span>
</div>

---
name: {Feature display name} test and verification contract

update-time: {YYYY-MM-DD HH:mm}

description: {One sentence describing the AC, risks, TDD modes and final gates covered by this test contract}

---
