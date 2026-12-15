# Local commits by agent and explicit doc sync

> Use §1 for one agent's contribution. Use §2–10 only for an explicit batch doc sync. Regular reverse sync follows `sync.md`. For system time see `sync.md` §2.3. For jump tags see `markdown.md`. This document defines the sync commands and `.fibo/index.json` v2 schema independently of project specs.

## 1. One local commit per agent and assignment

### 1.1 Decide at development wrap-up

Each agent, including agents running in different harnesses, finishes, verifies and commits its own work independently. Two sessions on the same feature still have separate contributions. No lead agent collects everyone's uncommitted work. For a single session delivering an entire epic, decide once after epic verification. Independently assigned agents finish their own verified scope without waiting for the epic. Only the epic owner reports epic completion after the epic gates pass.

Honor the user's explicit instructions for this assignment first. Complete applicable final verification, reverse sync and any required `diff.md` before publishing. Use §1.2 to prepare the isolated implementation diff **before** recording it. Previewing never authorizes a commit.

Read [config.md](../../config.md) in this skill. One `autocommit:true` line authorizes local publication without a prompt. Treat false, missing, unreadable, invalid or duplicate settings as disabled. When disabled and the user has given no commit instruction, offer once at delivery. Use `--explicit` only for a user-requested commit or an accepted offer. Honor a request to skip the commit even when enabled. Never push automatically.

```mermaid
flowchart TD
  evidence_001["Collect this session's edits"] --> select_002{"Entire file owned?"}
  select_002 -->|Yes| whole_003["Select literal file paths"]
  select_002 -->|No| isolate_004["Extract edits or split a patch"]
  whole_003 --> review_005["Preview and verify isolated diff"]
  isolate_004 --> review_005
  review_005 -->|Unclear ownership| report_006["Report overlap and keep work intact"]
  review_005 -->|Verified| sync_007["Sync docs and preview final contribution"]
  sync_007 --> allowed_008{"Commit authorized?"}
  allowed_008 -->|Yes| publish_009["Serialize publication and replay on latest HEAD"]
  allowed_008 -->|No| leave_010["Leave uncommitted"]
  publish_009 -->|Committed| verify_011["Check returned hash and remaining edits"]
  publish_009 -->|Already present| skip_012["Skip duplicate"]
  publish_009 -->|Changed context| isolate_004
```

### 1.2 Isolate and review this session's edits

**Before editing**, record the starting HEAD, staged and unstaged edits and untracked files for the affected paths. Retain the actual edits made by this session, including tests and docs. For shared paths keep a private before/after pair per edit or the exact patch sent to the editor. Check the pair against the intended edit. If another writer changed the file during that interval, exclude their lines. A time interval, a task file list, a clean start or shared staging alone cannot establish authorship.

At wrap-up reread `git status --short`, `git diff --cached`, `git diff` and any new files. **Always attempt isolation** when a path is shared. From each repository root run `scripts/agent-commit.py` in the installed `fibo-conventions` directory with Python 3.9+ and Git 2.36+. On Windows, use `py -3` in place of `python3` when appropriate. Replace the placeholders with actual paths.

```sh
python3 "<skill-root>/scripts/agent-commit.py" preview -- "src/owned.ts" "test/owned.test.ts"
python3 "<skill-root>/scripts/agent-commit.py" preview --edit "src/shared.ts" "<before>" "<after>" -- "src/owned.ts"
python3 "<skill-root>/scripts/agent-commit.py" preview --patch "<selected.patch>"
```

| Situation | Selection |
| --- | --- |
| Every change in the file belongs to this assignment | Pass exact repo-relative paths after `--`. Include both sides of a rename. Review new files, deletions, binary and mode changes in full. |
| Other edits in the same file | Pass `--edit PATH BEFORE AFTER` for each verified edit to an existing regular file, in application order. BEFORE and AFTER are private copies outside the worktree. The helper replays only the differences onto HEAD. |
| Mixed hunk, missing snapshots or a rejected replay | Use edit evidence to split the real diff down to the changed lines. Build a Git patch from current HEAD to just the owned version in a private location. Keep context lines from HEAD, remove unrelated additions and restore unrelated deletions as context. Pass it with `--patch`. Never temporarily undo a peer's edits in the checkout. |
| Both mixed and exclusive files | Combine the options in one preview. A shared path must never also appear in the whole-file list. |
| Overlapping edits with unclear attribution or a dependency on unfinished work | Try a finer split and verify it. If still unsafe, leave this contribution uncommitted and report the exact path, conflicting edits and attempted isolation. Keep others' staging intact. |

Preview writes a Git diff to stdout and `REVIEW <token>` to stderr. The token identifies the base, candidate tree and worktree/branch. Private indexes leave HEAD, shared staging and working files unchanged. Read the full preview against the session's edit evidence. The agent determines authorship and the helper checks content. Verify the isolated change can stand alone, rerunning affected checks on the candidate when a mixed checkout could mask a dependency. For `diff.md`, pass only the implementation preview to `fibo-recording-diff`. Preview again after adding this session's documentation edits. Remove private copies and patches after use.

### 1.3 Publish and verify

Use the final review token and a message drawn from its diff. Never substitute a fresh whole-file read, shared-index commit, broad staging, stash, reset or checkout for the reviewed selection.

```sh
python3 "<skill-root>/scripts/agent-commit.py" commit "<token>" -m "<summary>"
```

- The helper waits up to 15 seconds for Git's worktree index lock, replays the reviewed edits on the latest HEAD and separately updates a copy of the real index. It preserves unrelated staged and unstaged edits, including within one file. Already committed edits are skipped. An empty remainder creates no commit.
- Executable commit hooks run against a private checkout of the candidate with its own index. Ignored dependencies and local build outputs are absent there. Report hook failures and fix the underlying issue. Never bypass a required hook or signing setting. A post-commit error leaves the new commit in place.
- Overlap, changed branch, rewritten history, missing edits, unresolved Git operations, hook rejection or a competing ref update block publication. Recheck actual state and retry isolation when recoverable. On contention, wait for the writer and retry. Never remove another writer's lock or force an update.
- Verify `git show --format=fuller <returned-hash>`, the remaining staged and unstaged diffs and new-file status. Another agent may already have advanced HEAD. Report that exact hash and subject, a verified duplicate, or the specific failure. If the helper reports a published hash with a follow-up error, inspect that commit and the prepared index before any recovery. Never blindly repeat publication.
- Run `python3 "<skill-root>/test/scripts/test_agent_commit.py"` to exercise the helper in disposable repositories.

---

## 2. Explicit doc sync

Batch doc sync starts when the user asks to sync the docs or refresh their anchors. It analyzes the committed range `lastSyncHash..HEAD` using the sync helper. Working-tree changes enter that range after a separate commit.

```mermaid
flowchart TD
  sync_request_001["User requests doc sync"] --> ensure_index_002["Call ensure-index<br/>create or reconcile v2 schema"]
  ensure_index_002 -->|Failure| index_failure_003["Stop; keep the existing index unchanged"]
  ensure_index_002 -->|Success| list_repos_004["Call list-repos<br/>get repo layout and pre-check working tree"]
  list_repos_004 --> dirty_check_005{"Uncommitted changes?"}
  dirty_check_005 -->|Yes| dirty_prompt_006["Explain committed-range boundary<br/>ask whether to commit first"]
  dirty_check_005 -->|No| list_changes_007["Call list-changes<br/>get repo-wide change list"]
  dirty_prompt_006 -->|Continue| list_changes_007
  dirty_prompt_006 -->|Commit first| user_pause_008["Pause for the user's action"]
  list_changes_007 --> empty_check_009{"Is the list empty?"}
  empty_check_009 -->|Yes| no_changes_010["No doc sync needed<br/>refresh lastSyncTime"]
  empty_check_009 -->|No| fetch_diff_011["Call get-diff on files of interest"]
  fetch_diff_011 --> sync_docs_012["Sync docs from the diff"]
  sync_docs_012 --> update_index_013["Call update-index for changed repos<br/>advance hash and time"]
  update_index_013 --> sync_report_014["Output the sync report"]
  no_changes_010 --> update_index_013
```

---

## 3. `.fibo/index.json` — v2 schema

Fixed schema:

```json
{
  "schemaVersion": 2,
  "repos": [
    { "path": ".", "lastSyncHash": "", "lastSyncTime": "" }
  ]
}
```

Field constraints:
- **`schemaVersion`**: fixed as `2`. v1 is **not** auto-migrated; the user must manually delete `.fibo/index.json` and re-initialize.
- **`repos[]`**: all git repos under the project (including the root repo and nested sub-repos). Created or reconciled by `ensure-index` at the start of explicit sync; when there is currently no repo, `repos: []`.
- **`repos[].path`**: the relative path to the repo root (= the parent directory of `.fibo/`); the root repo itself is written as `"."`. Does not start with `/` or a drive letter.
- **`repos[].lastSyncHash`**: the full 40-char SHA of the latest commit **already analyzed** in the last sync; empty string initially.
- **`repos[].lastSyncTime`**: the local time the last sync completed, in the format `YYYY-MM-DD HH:mm`; empty string initially.
- The file lives at `.fibo/index.json` (in the `.fibo/` root, **not** `.fibo/docs/`).

---

## 4. Mandatory script invocation for batch doc sync

Run all batch doc sync baseline queries through `<skill-root>/scripts/sync-helper.{sh,ps1}`.

### 4.1 Locate the script path

| Platform | Path |
| --- | --- |
| POSIX (macOS / Linux / Git Bash) | `<skill-root>/scripts/sync-helper.sh` |
| Windows (native PowerShell) | `<skill-root>/scripts/sync-helper.ps1` |

`<skill-root>` = the absolute path of the directory where this skill `fibo-conventions` resides. Each agent (Claude Code / Codex / OpenCode etc.) locates its own skill root per its own convention.

### 4.2 Subcommand list

| Subcommand | Arguments | Output (stdout) | Failure exit code |
| --- | --- | --- | --- |
| `ensure-index` | none | none; creates a missing v2 schema or reconciles repo layout while preserving existing baselines | 2 / 5 / 8 |
| `list-repos` | none | JSON array: `[{ "path": ".", "hasUncommittedChanges": false }, ...]` | 5 (schema mismatch) |
| `list-changes` | none | JSON array: `[{ "repo": ".", "file": "src/foo.ts", "status": "M" }, ...]`; automatically filters common binary extensions | 5 |
| `get-diff` | `--repo <path> --file <relpath>` | Single-file unified diff; when the file is not in the change list, outputs empty and exits 0 | 3 / 6 / 7 |
| `update-index` | `--repo <path> --hash <40SHA>` | none (only writes `.fibo/index.json`) | 3 / 4 / 6 / 7 |

### 4.3 Common exit codes

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | Usage error (missing subcommand / unknown subcommand) |
| 2 | Cannot find the `.fibo/` directory (not inside a Fibo project) |
| 3 | An argument hit the dangerous-character blacklist or is an absolute path |
| 4 | Illegal hash format (not 40 hex chars) |
| 5 | An existing `.fibo/index.json` is unreadable or not v2 schema |
| 6 | Unknown flag |
| 7 | The path pointed to by `--repo` is not in `repos[]` |
| 8 | `ensure-index` could not write `.fibo/index.json` |

### 4.4 Invocation constraints

- ✅ **Must**: invoke all subcommands through the script itself, arguments filtered by the script's internal blacklist
- ✅ **Must**: invoke `ensure-index` once at the start of every explicit sync and continue only after it succeeds
- ❌ **Forbidden**: bypassing the script to call `git diff` / `git log` / `git show` directly
- ❌ **Forbidden**: chaining multiple subcommands into one shell pipeline passed to the shell (the script itself is the unified entry)
- ❌ **Forbidden**: letting `ensure-index` read source-file contents or write any working-tree file other than `.fibo/index.json`; it may inspect directory entries and `.git` marker existence only to discover repositories

---

## 5. Candidate MD retrieval rules

After `list-changes` gives the change-file list, you need to find "MD that mention these files" within the repo as candidate sync targets.

- **Scope**: **repo-wide `**/*.md`** (including `README.md`, `CHANGELOG.md`, `.fibo/docs/`, and MD anywhere else)
- **Exclude**: `.git/`, `node_modules/`, `dist/`, `build/`, `out/`, `coverage/`, other vendored directories
- **Hit condition**: the relative-path string of a change file appears **anywhere** in the MD file content
  - Including: paths in `href`, prose references, directory listings, paths in comments
- **Sort by hit count**: MD mentioned by multiple change files is processed first
- **Retrieval means**: use the current agent platform's "repo-wide content search" capability (e.g. ripgrep / a built-in grep tool); the script itself is not responsible for this step

---

## 6. Doc-update boundaries (removing the vague term "business-rule conflict")

| Situation | Example | Handling |
| --- | --- | --- |
| **Implementation-detail drift** | Line-number anchor moved, interface/test-file name changed, file renamed, a deleted symbol still referenced, runner command changed | Update paths, names, commands, and anchors from current code/config facts |
| **New-test layout violation** | A test marked `new` targets `src/a/c` but was created under `tests/`, beside the source, or outside `test/a/c` | Report contract error and return to planning/execution; do not normalize test.md to the wrong repository path |
| **Signed behavior or test oracle differs from code** | AC/TC expects 30s but implementation returns 60s; negative case is not enforced | Treat as implementation nonconformance; stop routine sync and route to repair, or obtain a new brainstorming sign-off if the behavior change is intentional |
| **Test evidence differs from claims** | test.md says PASS without a real run; latest run is FAIL/flaky; waiver has no explicit approval | Real execution wins; correct the evidence/status, never the oracle, and do not claim completion |
| **Implementation explanation is stale** | A call chain explained by design/diff has been replaced, while intended behavior is unchanged | Update factual description from code/real diff; keep obsolete implementation-detail history marked `stale, for reference only` where useful |
| **Code facts unclear / suspected bug** | Multi-branch behavior cannot be confirmed; implementation looks like it breaks the critical path; tests and code facts contradict each other | **Stop and report to the user**; do not use doc sync to paper over an uncertain implementation |
| **Report-type docs** (`reports/`) | Investigation / audit / retrospective snapshots | **Do not participate in this sync** (snapshot nature, per `docs-system.md` §2) |
| **Unrelated beautification** | Adjusting the layout of an unrelated section / fixing grammar | **Forbidden** to change while at it |

> 📌 `.fibo/docs/specs/**/{spec,design,test,plan,diff}.md` form the **living-contract quintet**. `design.md` triggers §9, `test.md` triggers §10, and `diff.md` is refreshed only from a real diff after final PASS or explicit WAIVED evidence.

---

## 7. Update `index.json` and the sync report

### 7.1 Update rules

- At sync start, `ensure-index` creates a missing v2 index or reconciles `repos[]`; it does not advance any `lastSyncHash` / `lastSyncTime`
- **Each repo with changes must call `update-index` once**, regardless of whether MD was actually changed this time
- `--hash` passes the **full 40-char SHA of the latest HEAD** (obtained via the current agent's "read file / run command" capability, e.g. one read-only `git rev-parse HEAD`)
- `--repo` passes the `path` (relative path) of the corresponding entry in `repos[]`
- `lastSyncTime` is filled by the script's local system time; the AI does **not** need to get the time itself

### 7.2 Sync-report format

The report is fully text-based, the git commands themselves do not appear:

```
Doc sync complete.

Repo layout: ., packages/ui
Analysis range:
  . :          lastSyncHash 7e8f9a0... → HEAD def5678...
  packages/ui: lastSyncHash empty → HEAD abc1234...
Repo-wide grep hit Y candidate MD

Doc sync report:
- README.md: Updated (fixed 1 interface name fooBar → fooBaz)
- .fibo/docs/specs/auth/spec.md: Updated (AC-3 implementation anchor 120-155 → 130-170)
- .fibo/docs/specs/auth/test.md: Updated (refreshed a test path and recorded the real final PASS; oracle unchanged)
- .fibo/docs/specs/auth/diff.md: Updated (refreshed 2 files / 4 hunks from the commit-range diff)
- .fibo/docs/specs/auth-legacy/design.md: Updated (marked an obsolete implementation path stale, for reference only; source of truth src/auth/session.ts:120-155)
- .fibo/docs/reports/2026-05-audit.md: No-update-needed (snapshot doc does not participate in sync)
- docs/legacy/old-plan.md: Skipped (code facts unclear, see the conversation above; stopped, no auto-change made)

.fibo/index.json advanced via update-index:
  . : lastSyncHash=def5678..., lastSyncTime=2026-05-14 09:15
  packages/ui: lastSyncHash=abc1234..., lastSyncTime=2026-05-14 09:15
```

---

## 8. Mandatory constraints for batch doc sync

- ✅ Start batch doc sync only on an explicit doc sync request
- ✅ Keep Git access read-only during batch doc sync
- ❌ Do not reuse the previous script output from memory / conversation history — re-call the script each time to get data
- ❌ Do not skip the leading `ensure-index`; if it fails, stop before `list-repos` and do not advance any baseline
- ❌ Do not bypass the script to assemble git commands directly
- ❌ Do not quietly modify MD without producing a report
- ❌ Do not skip the `update-index` call (even if no MD was changed this time, still advance the corresponding repo's `lastSyncHash` to the new HEAD)
- ❌ When code facts are unclear or a bug is suspected, pause and **do not update `index.json`** (keep the old hash, advance next time after the user decides)
- ❌ Do not skip the repo-wide search for candidate MD by looking only at `.fibo/docs/`
- ❌ `lastSyncHash` must be the full 40-char SHA, short hashes are not allowed
- ❌ Do not modify snapshot / tool artifacts like `.fibo/scripts/`, `.fibo/docs/reports/`
- ❌ Do not skip `test.md` or `diff.md`; test evidence comes from real execution, and diff hunks come from a real diff
- ❌ Do not rewrite signed AC or test oracle to match current code; route the mismatch to repair or a newly signed behavior change
- ❌ Do not delete obsolete implementation-detail history merely to fabricate consistency; preserve useful context with `stale, for reference only`

---

## 9. design.md consistency check

In the sync stage of this flow, for **every** candidate-hit `.fibo/docs/specs/<feature>/design.md`, do an extra "declaration vs reality" consistency check.

### 9.1 Check targets

- In design.md Section 3 "File list", the "path" column cells of the **"new"** and **"modified"** tables. The "unchanged" column does not participate in the check.
- The path can be an exact path or a glob (`path/glob/*.ts`). A glob is considered present as long as it matches at least 1 real file.

### 9.2 Check logic

```mermaid
flowchart LR
  parse_paths_001["Parse design.md §3<br/>collect new/modified paths"] --> existence_check_002{"Does each path or glob exist?"}
  existence_check_002 -->|Missing / 0 matches| missing_path_003["Record in the missing list"]
  existence_check_002 -->|Exists| existing_path_004["No correction needed"]
  missing_path_003 --> removal_report_005["Report design.md Updated<br/>removed stale path X"]
```

- The existence check is implemented cross-OS: use `ls <path>` / `Test-Path <path>` / `python -c "import os; print(os.path.exists('<path>'))"`, globs use shell wildcards.
- "Missing" means the code was deleted / renamed but design.md was not synced to remove it → mark `design.md: Updated (removed X)` in the report to remind the user.

### 9.3 What not to do (boundaries)

- ❌ **No interface-signature comparison** (grepping function names / class names) — it is high cost and prone to false positives.
- ❌ **Do not report "exists in reality but not declared in design"** — design only declares the main entries; adding a helper file is not a deviation.
- ❌ Do not do the same check on plan.md (plan.md's "files involved" was already injected via prompt to constrain the executor in the executing-plan stage).

### 9.4 Report examples (folded into §7.2)

```
- .fibo/docs/specs/auth/design.md: Updated (removed src/auth/old-helper.ts, because the actual file was deleted)
- .fibo/docs/specs/auth/design.md: No-update-needed (all 4 declared files exist)
```

---

## 10. test.md consistency check

For every candidate-hit `.fibo/docs/specs/<feature>/test.md`, perform a lightweight contract check without inventing or rerunning evidence:

1. Extract sibling spec.md AC IDs and test.md traceability-matrix AC / TC IDs.
2. Report a contract error if any spec AC lacks a TC or test.md references an unknown AC.
3. Check that every concrete test artifact declares origin `new` / `existing`, that its path exists, and that its `modify` / `read-only` access agrees with plan.md; `none` has neither path nor origin. A missing origin is a contract error because the layout rule cannot be adjudicated.
4. For every test artifact marked `new`, require an owning production `src/...` path or an explicit `shared-support` reason. Resolve the nearest owning project root and verify that a source-mapped artifact preserves the post-`src/` directory under sibling `test/` (`src/a/c` → `test/a/c`); shared support must still be under that project's `test/`. A mismatch is a contract error, not implementation-detail drift.
5. For `existing` artifacts, missing or renamed paths are implementation-detail drift and may be corrected from repo facts; existing historical locations do not waive step 4 for new files.
6. If final state is PASS, require applicable TC to be `[√] final-passed` and latest-evidence entries containing command, environment/revision or identifiable worktree snapshot, and PASS result. Evidence must correspond to the implementation being synchronized.
7. If final state is WAIVED, require an explicit approval statement plus scope, reason, and impact.

```mermaid
flowchart LR
  collect_contract_001["Read sibling spec AC + test matrix"] --> coverage_check_002{"AC↔TC complete and bounded?"}
  coverage_check_002 -->|No| contract_error_003["Report Not-updated<br/>return to planning"]
  coverage_check_002 -->|Yes| layout_check_004{"New tests mirror src→test?"}
  layout_check_004 -->|No| layout_error_005["Report Not-updated<br/>return to planning/execution"]
  layout_check_004 -->|Yes| path_check_006{"Declared test paths exist?"}
  path_check_006 -->|No, existing-path drift| path_drift_007["Correct existing path facts<br/>oracle unchanged"]
  path_check_006 -->|Yes| evidence_check_008{"PASS/WAIVED evidence complete?"}
  path_drift_007 --> evidence_check_008
  evidence_check_008 -->|No| evidence_error_009["Report Not-updated<br/>return to fibo-testing Verify"]
  evidence_check_008 -->|Yes| contract_ok_010["No-update-needed or factual update"]
```

Boundaries:

- Do not change Given/When/Then, expected values, thresholds, or test level merely to make the check pass.
- Do not repair a new-test layout violation by changing only design.md/test.md/plan.md; the test source must be moved through a newly validated plan boundary before sync can complete.
- Do not fabricate a command result or treat an earlier revision/worktree snapshot's PASS as current evidence after behavior, commands, or implementation changed.
- A contract error blocks claiming synchronized completion, but does not authorize commit-sync to edit production/test code.

---
name: Local commits by agent and explicit doc sync conventions

update-time: 2026-12-14 17:30

description: Per-agent commits and committed-history doc sync

---
