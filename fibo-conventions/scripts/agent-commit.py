#!/usr/bin/env python3
"""Review a session's explicit files or patch and publish just those edits locally."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from difflib import SequenceMatcher
from pathlib import Path
from typing import Iterator, NamedTuple, Optional

CONFIG = Path(__file__).resolve().parents[1] / "config.md"
LOCK_WAIT_SECONDS = 15


class Entry(NamedTuple):
    """A version of one path in Git's canonical encoding, including its executable bit."""

    mode: str
    blob: str


def git(*args: str, index: Optional[Path] = None, content: bytes = b"",
        allowed: tuple[int, ...] = (0,), checkout: Optional[Path] = None) -> bytes:
    """Keep pathspecs literal and isolate commands that could change the staging area."""
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    if checkout:
        # The private checkout lives in <worktree git dir>/<session>/checkout.
        env.update(GIT_WORK_TREE=str(checkout), GIT_DIR=str(checkout.parent.parent))
    result = subprocess.run(["git", "--literal-pathspecs", *args], input=content,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=checkout)
    if result.returncode not in allowed:
        raise ValueError((result.stderr or result.stdout).decode(errors="replace").strip()
                         or f"git {args[0]} failed ({result.returncode})")
    return result.stdout


def resolve_head() -> str:
    """Use a separate marker for the first commit on an unborn branch."""
    return git("rev-parse", "--verify", "-q", "HEAD", allowed=(0, 1)).decode().strip()


def resolve_base(head: str) -> str:
    """Supply an empty tree for a repository with no commits."""
    return head or git("mktree").decode().strip()


def review_scope(directory: Path) -> str:
    """Prevent replay after changing branches or switching worktrees at the same commit."""
    branch = git("symbolic-ref", "-q", "HEAD", allowed=(0, 1))
    return hashlib.sha256(os.fsencode(directory) + b"\0" + branch).hexdigest()[:16]


def check_repository(directory: Path) -> None:
    """Avoid consuming merge, replay or conflict state owned by another Git operation."""
    for name in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-apply",
                 "rebase-merge", "sequencer", "BISECT_START"):
        if (directory / name).exists():
            raise ValueError(f"Git operation in progress ({name})")
    if git("ls-files", "--unmerged", "-z"):
        raise ValueError("Unmerged index entries")


def allows_automatic_commit() -> bool:
    """Require a single valid opt-in even if the skill is installed outside the repository."""
    try:
        lines = CONFIG.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return False
    settings = [line.strip() for line in lines if re.match(r"\s*autocommit\b", line, re.I)]
    return settings == ["autocommit:true"]


def verify_path(path: str) -> None:
    """Reject directories, path traversal and ambiguous spelling before selecting whole files."""
    if (not path or Path(path).is_absolute() or any(piece in {"", ".", "..", ".git"}
            for piece in path.split("/")) or (os.name == "nt" and "\\" in path)):
        raise ValueError(f"Expected an exact repository-relative file path: {path!r}")
    if Path(path).is_dir() and not Path(path).is_symlink():
        raise ValueError(f"Directory selection is not allowed: {path}")


def read_entries(index: Path, paths: list[str]) -> dict[str, Entry]:
    """Read the exact index entries, refusing submodules, directory matches and conflicts."""
    entries = {}
    for row in git("ls-files", "--stage", "-z", "--", *paths, index=index).split(b"\0"):
        if row:
            fields, name = row.split(b"\t", 1)
            mode, blob, stage = fields.decode().split()
            path = os.fsdecode(name)
            if path not in paths or stage != "0" or mode == "160000":
                raise ValueError(f"Unsupported index entry: {path}")
            entries[path] = Entry(mode, blob)
    return entries


def write_entries(index: Path, versions: dict[str, Optional[Entry]], length: int) -> None:
    """Replace only selected paths, keeping every unrelated staged object and flag."""
    records = bytearray()
    for path, entry in versions.items():
        mode, blob = entry or Entry("0", "0" * length)
        records.extend(f"{mode} {blob}\t".encode() + os.fsencode(path) + b"\0")
    git("update-index", "-z", "--index-info", index=index, content=records)


def line_edits(original: list[bytes], version: list[bytes]) -> Iterator[tuple]:
    """Separate adjacent replacements so two agents can edit different lines in one hunk."""
    for kind, start, end, left, right in SequenceMatcher(
            None, original, version, autojunk=False).get_opcodes():
        if kind == "equal":
            continue
        if kind == "replace" and end - start == right - left:
            for offset in range(end - start):
                yield start + offset, start + offset + 1, (version[left + offset],)
        else:
            yield start, end, tuple(version[left:right])


def combine(path: str, original: Optional[Entry], selected: Optional[Entry],
            other: Optional[Entry], layer: str) -> Optional[Entry]:
    """Replay reviewed edits once, merging only disjoint edits or exact duplicates."""
    if selected == original or selected == other:
        return other
    if other == original:
        return selected
    conflict = ValueError(f"Overlapping edits in {layer}: {path}. Re-isolate and preview.")
    if not original or not selected or not other:
        raise conflict
    if any(item.mode not in {"100644", "100755"} for item in (original, selected, other)):
        raise conflict
    mode = other.mode if original.mode == selected.mode else selected.mode
    if selected.blob in {original.blob, other.blob}:
        return Entry(mode, other.blob)
    if other.blob == original.blob:
        return Entry(mode, selected.blob)

    versions = [git("cat-file", "blob", item.blob) for item in (original, selected, other)]
    if any(b"\0" in version for version in versions):
        raise conflict
    base, own, current = [version.splitlines(keepends=True) for version in versions]
    edits = set(line_edits(base, own)) | set(line_edits(base, current))
    merged = bytearray()
    previous, cursor = -1, 0
    for start, end, replacement in sorted(edits):
        if start < cursor or start == previous:
            raise conflict
        merged.extend(b"".join(base[cursor:start]))
        merged.extend(b"".join(replacement))
        previous, cursor = start, end
    merged.extend(b"".join(base[cursor:]))
    return Entry(mode, git("hash-object", "-w", "--stdin", content=merged).decode().strip())


def changed_paths(base: str, tree: str) -> list[str]:
    """Treat renames as a deletion and an addition so neither endpoint can escape review."""
    names = git("diff", "--no-renames", "--name-only", "-z", base, tree, "--")
    paths = [os.fsdecode(name) for name in names.split(b"\0") if name]
    for path in paths:
        verify_path(path)
    return paths


def load_tree(index: Path, tree: str, paths: list[str]) -> dict[str, Entry]:
    """Materialize a tree in a private index without checking out any files."""
    git("read-tree", tree, index=index)
    return read_entries(index, paths)


def check_live(scratch: Path, base: str, original: dict[str, Entry],
               selected: dict[str, Optional[Entry]]) -> None:
    """The selected changes must still be present in the working files, including file modes."""
    paths = list(selected)
    git("read-tree", base, index=scratch)
    git("add", "--", *paths, index=scratch)
    live = read_entries(scratch, paths)
    for path, version in selected.items():
        current = live.get(path)
        if combine(path, original.get(path), version, current, "working tree") != current:
            raise ValueError(f"Reviewed change missing from working tree: {path}")


def extract_edits(index: Path, edits: list[list[str]]) -> None:
    """Replay successive before/after deltas while excluding foreign context in each pair."""
    for path, before, after in edits:
        verify_path(path)
        current = read_entries(index, [path]).get(path)
        if not current or current.mode not in {"100644", "100755"}:
            raise ValueError(f"Use --edit only for existing regular files: {path}")
        # Honor the repository's clean filters and line endings for the target path.
        blobs = git("hash-object", "-w", "--path=" + path, "--", before, after).decode().splitlines()
        left, right = (Entry(current.mode, blob) for blob in blobs)
        owned = combine(path, left, right, current, "edit snapshots")
        write_entries(index, {path: owned}, len(current.blob))


def preview(args: argparse.Namespace, directory: Path, scratch: Path) -> None:
    """Show the exact diff used for diff.md and bind publication to immutable Git objects."""
    if not args.files and not args.patch and not args.edit:
        raise ValueError("Supply exact files, --edit snapshots or a selected --patch")
    if any(path in args.files for path, _, _ in args.edit):
        raise ValueError("Do not select an edited file as a whole file too")
    for path in args.files:
        verify_path(path)
    scope, head = review_scope(directory), resolve_head()
    base = resolve_base(head)
    git("read-tree", base, index=scratch)
    if args.files:
        # A deleted directory is still a recursive pathspec in HEAD.
        read_entries(scratch, args.files)
        git("add", "--", *args.files, index=scratch)
        if set(changed_paths(base, git("write-tree", index=scratch).decode().strip())) - set(args.files):
            raise ValueError("Whole-file selection expanded beyond the named paths")
    extract_edits(scratch, args.edit)
    if args.patch:
        git("apply", "--cached", "--recount", "--whitespace=nowarn", "-",
            index=scratch, content=args.patch.read_bytes())
    tree = git("write-tree", index=scratch).decode().strip()
    paths = changed_paths(base, tree)
    if not paths:
        raise ValueError("No changes to preview")
    selected = read_entries(scratch, paths)
    original = load_tree(scratch, base, paths)
    check_live(scratch, base, original, {p: selected.get(p) for p in paths})
    if resolve_head() != head or review_scope(directory) != scope:
        raise ValueError("HEAD changed during preview. Review again.")
    patch = git("diff", "--full-index", "--binary", "--no-renames", "--no-ext-diff",
                "--no-textconv", "--no-color", "--src-prefix=a/", "--dst-prefix=b/",
                base, tree, "--")
    sys.stdout.buffer.write(patch)
    print(f"REVIEW {head or 'root'}:{tree}:{scope}", file=sys.stderr)


@contextmanager
def reserve_index(index: Path) -> Iterator[Path]:
    """Serialize writers using Git's own worktree lock. Never break a peer's lock."""
    lock = index.with_name(index.name + ".lock")
    deadline = time.monotonic() + LOCK_WAIT_SECONDS
    while True:
        try:
            with lock.open("xb") as handle:
                owner = os.fstat(handle.fileno())
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise ValueError(f"Busy index: {lock}. Retry after its owner finishes.")
            time.sleep(0.1)
    try:
        yield lock
    finally:
        # Publication renames our lock. Another writer may already hold a new one.
        try:
            if os.path.samestat(owner, lock.stat()):
                lock.unlink()
        except FileNotFoundError:
            pass


def reconcile_staging(index: Path, prepared: Path, previous: dict[str, Entry],
                      changes: dict[str, Optional[Entry]], length: int) -> None:
    """Advance the real index by exactly the reviewed delta to avoid a staged inverse."""
    paths = list(changes)
    if index.exists():
        shutil.copy2(index, prepared)
    else:
        git("read-tree", "--empty", index=prepared)
    staged = read_entries(prepared, paths)
    for row in git("ls-files", "-v", "-z", "--", *paths, index=prepared).split(b"\0"):
        if row and not row.startswith(b"H "):
            raise ValueError(f"Special index flags on {os.fsdecode(row[2:])}")
    updated = {p: combine(p, previous.get(p), entry, staged.get(p), "staging area")
               for p, entry in changes.items()}
    write_entries(prepared, updated, length)
    checked = read_entries(prepared, paths)
    if any(checked.get(p) != entry for p, entry in updated.items()):
        raise ValueError("Could not preserve staging")


def run_hook(candidate: Path, name: str, *args: str) -> None:
    """Keep file-writing hooks off the shared checkout, including on rejection."""
    hooks = Path(os.fsdecode(git("rev-parse", "--path-format=absolute", "--git-path", "hooks")
                             .rstrip(b"\n")))
    checkout = candidate.parent / "checkout"
    if not (hooks / name).is_file() or not os.access(hooks / name, os.X_OK):
        return
    if not checkout.exists():
        checkout.mkdir()
        git("checkout-index", "--all", index=candidate, checkout=checkout)
    git("-c", f"core.hooksPath={hooks}", "hook", "run", name, "--", *args,
        index=candidate, checkout=checkout)
    if name != "post-commit" and git("diff", "--no-ext-diff", "--name-only", "-z",
                                      index=candidate, checkout=checkout):
        raise ValueError(f"{name} rewrote candidate files. Review before retrying.")


def make_commit(candidate: Path, head: str, tree: str, message: str) -> tuple[str, str]:
    """Run commit checks against the isolated index before creating an unpublished commit."""
    message_file = candidate.with_name("message")
    message_file.write_bytes(message.strip().encode() + b"\n")
    run_hook(candidate, "pre-commit")
    run_hook(candidate, "prepare-commit-msg", str(message_file), "message")
    run_hook(candidate, "commit-msg", str(message_file))
    body = message_file.read_bytes().strip()
    if not body:
        raise ValueError("Empty commit message")
    if git("write-tree", index=candidate).decode().strip() != tree:
        raise ValueError("Hook changed the reviewed index. Recheck the diff before committing.")
    parents = ["-p", head] if head else []
    signed = git("config", "--bool", "--get", "commit.gpgSign", allowed=(0, 1)).strip()
    signing = ["-S"] if signed == b"true" else []
    commit = git("commit-tree", tree, *parents, *signing, content=body + b"\n").decode().strip()
    return commit, body.splitlines()[0].decode(errors="replace")


def publish(args: argparse.Namespace, directory: Path, scratch: Path) -> None:
    """Rebase only the reviewed contribution and publish it with an expected-old-HEAD check."""
    if not args.explicit and not allows_automatic_commit():
        raise ValueError("Automatic commits disabled. Use --explicit only with user authorization.")
    if not args.message.strip():
        raise ValueError("Empty commit message")
    start, tree, scope = args.review.split(":")
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", tree) or (
            start != "root" and not re.fullmatch(r"[0-9a-f]{%d}" % len(tree), start)):
        raise ValueError("Invalid review. Preview again.")
    if git("cat-file", "-t", tree) != b"tree\n":
        raise ValueError("Expected a reviewed tree")
    base = resolve_base("" if start == "root" else start)
    paths = changed_paths(base, tree)
    if not paths:
        raise ValueError("Empty review")
    original = load_tree(scratch, base, paths)
    reviewed = load_tree(scratch, tree, paths)
    candidate = scratch.with_name("candidate")
    index = directory / "index"
    with reserve_index(index) as lock:
        check_repository(directory)
        head = resolve_head()
        if scope != review_scope(directory):
            raise ValueError("Branch or worktree changed. Preview again.")
        if start != "root" and head != start:
            if not head:
                raise ValueError("Branch no longer has a commit. Preview again.")
            git("merge-base", "--is-ancestor", start, head)
        current = resolve_base(head)
        previous = load_tree(candidate, current, paths)
        changes = {}
        for path in paths:
            entry = combine(path, original.get(path), reviewed.get(path), previous.get(path), "HEAD")
            if entry != previous.get(path):
                changes[path] = entry
        if not changes:
            print("Reviewed changes already committed. No new commit.")
            return
        if head and not index.exists():
            raise ValueError("Missing Git index")
        write_entries(candidate, changes, len(tree))
        result = git("write-tree", index=candidate).decode().strip()
        if set(changed_paths(current, result)) != set(changes):
            raise ValueError("Unexpected paths after replay. Preview again.")
        check_live(scratch, current, previous, changes)
        prepared = scratch.with_name("staging")
        reconcile_staging(index, prepared, previous, changes, len(tree))
        commit, subject = make_commit(candidate, head, result, args.message)
        check_live(scratch, current, previous, changes)
        if scope != review_scope(directory):
            raise ValueError("Branch changed during commit. Preview again.")
        # Git replaces its output index by rename. Keep a stable lock inode throughout.
        shutil.copy2(prepared, lock)
        git("update-ref", "-m", "commit: " + subject, "HEAD", commit, head or "0" * len(tree))
        try:
            os.replace(lock, index)
        except OSError as error:
            recovery = directory / ("agent-index-" + commit)
            lock.rename(recovery)
            raise ValueError(f"Published {commit} but index installation failed: {error}. "
                             f"Prepared index saved at {recovery}. Do not recommit.") from error
    print(f"Committed {commit} {subject}")
    try:
        run_hook(candidate, "post-commit")
    except ValueError as error:
        print(f"Commit exists. post-commit failed: {error}", file=sys.stderr)
    if git("rev-parse", commit + "^{tree}").decode().strip() != result:
        raise ValueError(f"Unexpected tree in published commit {commit}. Do not recommit.")


def main() -> None:
    """Resolve the invoking worktree, keeping temporary indexes out of tracked paths."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    review = commands.add_parser("preview", allow_abbrev=False, help="print a diff and review token")
    review.add_argument("--edit", action="append", nargs=3, default=[],
                        metavar=("PATH", "BEFORE", "AFTER"), help="replay one verified edit pair")
    review.add_argument("--patch", type=Path, help="current HEAD to owned edits, in Git patch format")
    review.add_argument("files", nargs="*", help="literal files owned in full, relative to repo root")
    commit = commands.add_parser("commit", allow_abbrev=False, help="publish a reviewed diff locally")
    commit.add_argument("review", help="the token on the REVIEW line")
    commit.add_argument("-m", "--message", required=True)
    commit.add_argument("--explicit", action="store_true", help="user explicitly authorized this commit")
    args = parser.parse_args()
    if os.environ.get("GIT_INDEX_FILE"):
        raise ValueError("Run from the worktree with its normal index")
    if git("rev-parse", "--show-prefix").strip() or git("rev-parse", "--is-inside-work-tree").strip() != b"true":
        raise ValueError("Run from the repository root")
    directory = Path(os.fsdecode(git("rev-parse", "--absolute-git-dir").rstrip(b"\n")))
    with tempfile.TemporaryDirectory(prefix="agent-commit-", dir=directory) as work:
        scratch = Path(work) / "scratch"
        if args.command == "preview":
            preview(args, directory, scratch)
        else:
            publish(args, directory, scratch)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(f"agent-commit: {error}")
