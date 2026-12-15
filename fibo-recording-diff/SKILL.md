---
name: fibo-recording-diff
description: Use AFTER fibo-executing-plan has completed tasks and fibo-testing has recorded final PASS or explicit WAIVED evidence, during code-change reverse sync, and BEFORE commit-sync when a feature diff.md needs to be generated or refreshed. Records a file-first implementation explanation from the current agent's isolated diff/patch, including test hunks and related TC where useful. Does NOT change production/test code, spec AC, test oracle/results, design decisions, plan status, or commit anything.
---

# Fibo diff-recording skill

> This skill, after implementation is complete, turns the real diff into `.fibo/docs/specs/<feature>/diff.md`.
> The goal is not to make a code-review checklist, but to let the user understand each changed file at two levels: first the file-level change summary, then every hunk's design logic along one coherent upstream-to-downstream main line.

---

## Overall flow

```mermaid
flowchart TD
  done_001["Tasks resolved + final verification PASS/WAIVED"] --> locate_002["Locate the feature directory"]
  locate_002 --> collect_003["Identify this session’s implementation diff"]
  collect_003 --> order_004["Organize files in reading order"]
  order_004 --> summarize_005["Summarize changes file by file"]
  summarize_005 --> explain_006["Explain design logic hunk by hunk"]
  explain_006 --> graph_007["Add a related-logic Mermaid diagram"]
  graph_007 --> write_008["Write diff.md and refresh the meta-info"]
```

---

## Step 0: Gate

Before entering this skill, the following must be satisfied:

- `.fibo/docs/specs/<feature>/spec.md`, `design.md`, `test.md`, and `plan.md` already exist
- test.md records final `PASS`, or an explicit `WAIVED` entry with scope/reason/impact; plain `FAIL` blocks normal diff recording
- Implementation tasks are resolved, code changes are wrapping up into reverse sync, or the user explicitly requests "record the current diff"
- The agent has a verifiable implementation patch for this assignment or an explicit user-specified scope for a separate recording request

Handling when not satisfied:

- Cannot find the feature directory and cannot uniquely infer it from context → just ask the user which `.fibo/docs/specs/<feature>/` to record
- No real diff / patch → stop and explain that a hunk-level record cannot be generated; making up hunks from memory is forbidden
- The diff clearly conflicts with the spec's business intent → stop and report the conflict; do not generate a diff.md that papers over the problem
- test.md is FAIL or lacks final evidence → return to `fibo-testing` Verify; do not imply completion through diff recording

---

## Step 1: Read the conventions and the template

Before writing, you must read:

- The `fibo-conventions` resource `references/conventions/markdown.md`
- The `fibo-conventions` resource `references/conventions/docs-system.md`
- The sibling `test.md` final status and TC mapping (read-only; do not duplicate its strategy/evidence)
- This skill's resource `references/diff.template.md`

When you need to write `update-time`, actually run the command to get the current system time per `fibo-conventions`' cross-OS rule.

---

## Step 2: Collect this agent's implementation diff

1. At development wrap-up, use the reviewed implementation preview from [commit-sync.md §1.2](../fibo-conventions/references/conventions/commit-sync.md#12-isolate-and-review-this-sessions-edits). This applies even with automatic commits disabled. Outside Git, use the executor's verified edit pairs or patch. Exclude the diff record itself.
2. Check every hunk against this session's edits. Another harness can work on the same feature, file or hunk. Shared staged and unstaged diffs are evidence for splitting, never an automatic selection. If a mixed hunk cannot be isolated, report its path and keep the record intact.
3. For a separate user-directed recording or explicit history sync, use only the specified patch, commit or range. A recording request grants no permission to commit.

When another agent has updated the same `diff.md`, reread it and preserve their text. Update only the sections for this contribution, verify anchors against current files, and return the record's own edit separately for the final commit preview. If two explanations overlap inseparably, report that conflict before overwriting anything.

- Only record changed files / hunks that actually exist
- Do not paste large chunks of raw diff into the document
- Every hunk must map to a `class=code` tag: a whole file uses `#path/to/file.ts?class=code`, a range uses `#path/to/file.ts:10-40?class=code`, a single line uses `#path/to/file.ts:42?class=code`; do not write a single line as `42-42`
- For a pure-deletion hunk, use a context line still present near the deletion location; when it cannot be located stably, point to the whole file and explain the reason

---

## Step 3: Determine the reading order

The file order of `diff.md` follows the order in which "the user understands the logic", not a mechanical arrangement by git output order.

Recommended ordering:

1. Entry / dispatch: user actions, command entries, event entries, public APIs
2. Contract / types: DTOs, interfaces, config, type definitions
3. Core logic: state, algorithms, business rules, data transforms
4. Adapter layer: backend services, storage, network, bridge layers
5. Presentation layer: UI components, interaction feedback, styles
6. Tests / docs / supporting config; when test hunks prove a TC, name the related `TC-NN`

If the real call chain differs from the order above, follow the call chain, and explain in the "reading order" table why it is read first.

---

## Step 4: Summarize each file, then explain hunk by hunk

For every changed file, write the file section in this fixed order:

1. **File role**: state where the file sits in the implementation main line, such as entry, contract, core logic, adapter, presentation, test, or supporting config
2. **File-level change summary**: aggregate the file's main behavioral, responsibility, contract, state-flow, or data-flow changes, using as many bullets or paragraphs as needed to make the meaning clear
3. **Hunk explanations**: explain the real hunks under that file with code anchors

The file-level summary is mandatory even when the file contains only one hunk. Keep the three levels distinct:

- File role explains **where the file participates** in the overall change
- File-level change summary explains **what changed across the file as a whole**
- Hunk explanations provide **the anchored design reasoning and context for each concrete change segment**

Do not impose a fixed word, sentence, paragraph, or bullet count on the file-level summary or on any hunk field. Write as much as needed to make the behavior, design reason, and context relationship unambiguous; stop when additional text would add no meaning. Avoid filler, repetition, and line-by-line restatement of the raw diff.

Do not turn the file-level summary into a list of line numbers, filenames, or hunk titles, and do not copy the hunk explanations verbatim. It must be a clear synthesis that lets the reader understand the file before drilling into individual hunks.

Each hunk subsection answers only what the user truly cares about:

- **What this change does**: describe the behavioral change of the code with enough detail to make its meaning clear, without restating the literal additions/deletions of the diff
- **Why it is designed this way**: explain why this hunk chose the current approach, and point out the avoided alternative when necessary
- **Context connection**: explain whose input it receives, whose subsequent logic it affects, and how it works with other hunks in the same file / across files

Do not write these fields by default:

- `Impact scope`
- `Review focus`
- `Verification method`
- Vague "note the tests" / "confirm no regression"

Unless the user explicitly requests a review checklist, `diff.md` is an explanation document, not a test plan or test report. It may cite `TC-NN` and explain test hunks, but test strategy, commands, results, flaky state, and waiver evidence remain in test.md.

---

## Step 5: Draw the related-logic view

When any one condition is met, a Mermaid + `class=graph` tag must be added:

- One behavior spans 2 or more files
- Multiple hunks jointly complete one state flow / call chain / data flow
- A hunk alone is hard to understand as to why this set of changes is needed

Tag rules for the diagram:

- Inside an ordinary `.md`, a graph tag's `id` / `href` must bind to the current `diff.md`'s own path, e.g. `.fibo/docs/specs/<feature>/diff.md:1`
- Mermaid node IDs use `{semantic_name}_{NNN}`, each diagram starting from `_001`
- JSON `nodes[].id/name` must be character-for-character identical to the Mermaid nodes
- Set `isJumpable=true` when a node can jump to code, and provide a relative path and line number; only at the abstract stage is `isJumpable=false`

---

## Step 6: Write and wrap up

When writing `.fibo/docs/specs/<feature>/diff.md`:

- Use the section skeleton of `references/diff.template.md`
- Inside every file section, keep the fixed order `File role → File-level change summary → Hunk explanations`
- Keep the `name/update-time/description` meta-info block at the end
- Write `description` as "records the reading order, file-level change summaries, hunk design logic, and cross-file relationships of this implementation diff"
- Do not modify `spec.md`'s AC, `design.md`'s decisions, `test.md`'s oracle/results, or `plan.md`'s task status

After completion, report only:

```
diff record complete:
- Output: .fibo/docs/specs/<feature>/diff.md
- Covers: N files / M hunks
- Logic diagrams: K
```

---
name: Fibo diff-recording skill

update-time: 2026-12-14 17:27

description: Record each agent’s verified implementation diff

---
