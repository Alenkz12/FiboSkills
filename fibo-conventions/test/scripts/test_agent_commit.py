"""Integration checks against real, disposable repositories with no user Git config."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
SOURCE = SKILL / "scripts" / "agent-commit.py"


class AgentCommitTests(unittest.TestCase):
    """Each agent runs in a fresh process, sharing only its repository with peers."""

    def setUp(self) -> None:
        """Keep the config, Git metadata, patches and the worktree private to this case."""
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.repo = self.root / "work"
        self.repo.mkdir()
        self.script = self.root / "scripts" / SOURCE.name
        self.script.parent.mkdir()
        shutil.copyfile(SOURCE, self.script)
        self.config = self.root / "config.md"
        self.config.write_text("autocommit:true\n")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Commit Tester")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "core.autocrlf", "false")

    def git(self, *args: str) -> bytes:
        """Read bytes so a test can compare exact committed, staged and worktree content."""
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env)

    def write(self, path: str, content: bytes) -> None:
        """Create a worktree version without newline conversion."""
        (self.repo / path).write_bytes(content)

    def seed(self) -> None:
        """Make a small fixture whose adjacent lines normally share a single hunk."""
        self.write("shared", b"one\ntwo\nthree\nfour\n")
        self.write("other", b"other\n")
        self.git("add", "--", "shared", "other")
        self.git("commit", "-qm", "base")

    def start(self, *args: str) -> subprocess.Popen:
        """Use separate processes so overlapping commits exercise the real lock."""
        return subprocess.Popen([sys.executable, self.script, *args], cwd=self.repo,
                                env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def call(self, *args: str, fails: bool = False) -> tuple[bytes, bytes]:
        """Assert command status and retain both output streams for failure diagnostics."""
        process = self.start(*args)
        stdout, stderr = process.communicate(timeout=30)
        self.assertEqual(process.returncode != 0, fails, (args, stdout, stderr))
        return stdout, stderr

    def preview(self, *args: str) -> str:
        """Return the reference to the immutable candidate printed separately from its diff."""
        _, stderr = self.call("preview", *args)
        return stderr.decode().split("REVIEW ")[1].strip()

    def part(self, before: str, after: str) -> str:
        """Replay only one edit even when other changes touch the same context lines."""
        original = self.git("show", "HEAD:shared")
        live = (self.repo / "shared").read_bytes()
        self.write("shared", original.replace(before.encode(), after.encode()))
        patch = self.root / "selected.patch"
        patch.write_bytes(self.git("diff", "--binary", "HEAD", "--", "shared"))
        self.write("shared", live)
        return self.preview("--patch", str(patch))

    def test_mixed_file_and_unrelated_staging(self) -> None:
        self.seed()
        self.write("shared", b"ONE\ntwo\nthree\nfour\n")
        self.write("other", b"staged\n")
        self.git("add", "--", "shared", "other")
        self.write("other", b"unstaged\n")
        live = b"ONE\nTWO\nTHREE\nfour\n"
        self.write("shared", live)
        index = self.repo / ".git/index"
        before = index.read_bytes()
        ticket = self.part("two", "TWO")
        self.assertEqual(index.read_bytes(), before)
        self.call("commit", ticket, "-m", "only two")
        self.assertEqual(self.git("show", "HEAD:shared"), b"one\nTWO\nthree\nfour\n")
        self.assertEqual(self.git("show", ":shared"), b"ONE\nTWO\nthree\nfour\n")
        self.assertEqual((self.repo / "shared").read_bytes(), live)
        self.assertEqual(self.git("show", "HEAD:other"), b"other\n")
        self.assertEqual(self.git("show", ":other"), b"staged\n")
        self.assertEqual((self.repo / "other").read_bytes(), b"unstaged\n")

    def test_two_harnesses_and_duplicate(self) -> None:
        self.seed()
        self.write("shared", b"ONE\nTWO\nthree\nfour\n")
        first, second = self.part("one", "ONE"), self.part("two", "TWO")
        processes = [self.start("commit", token, "-m", who)
                     for token, who in [(first, "codex"), (second, "claude")]]
        for process in processes:
            output = process.communicate(timeout=30)
            self.assertEqual(process.returncode, 0, output)
        self.assertEqual(self.git("status", "--porcelain"), b"")
        self.assertEqual(set(self.git("log", "-2", "--format=%s").splitlines()), {b"codex", b"claude"})
        for revision in ("HEAD", "HEAD^"):
            self.assertEqual(self.git("show", "--numstat", "--format=", revision), b"1\t1\tshared\n")
        self.assertIn(b"already", self.call("commit", first, "-m", "duplicate")[0])
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), b"3\n")

    def test_extract_edits_with_different_foreign_context(self) -> None:
        self.seed()
        pairs = [
            (b"ONE\ntwo\nthree\nfour\n", b"ONE\nTWO\nthree\nfour\n"),
            (b"ONE\nTWO\nTHREE\nfour\n", b"ONE\nTWO\nTHREE\nFOUR\n"),
        ]
        args = []
        for number, (before, after) in enumerate(pairs):
            left, right = self.root / f"{number}.before", self.root / f"{number}.after"
            left.write_bytes(before)
            right.write_bytes(after)
            args.extend(["--edit", "shared", str(left), str(right)])
        self.write("shared", pairs[-1][1])
        self.write("other", b"whole\n")
        patch, stderr = self.call("preview", *args, "--", "other")
        self.assertIn(b"+TWO", patch)
        self.assertNotIn(b"+THREE", patch)
        self.assertNotIn(b"+ONE", patch)
        self.call("commit", stderr.decode().split("REVIEW ")[1].strip(), "-m", "two edits")
        self.assertEqual(self.git("show", "HEAD:shared"), b"one\nTWO\nthree\nFOUR\n")
        self.assertEqual(self.git("show", "HEAD:other"), b"whole\n")
        self.assertEqual((self.repo / "shared").read_bytes(), pairs[-1][1])

    def test_branch_change_and_competing_commit(self) -> None:
        self.seed()
        self.write("shared", b"own\n")
        ticket = self.preview("--", "shared")
        self.git("switch", "-qc", "peer")
        self.call("commit", ticket, "-m", "wrong branch", fails=True)
        self.git("switch", "-q", "main")
        self.write("shared", b"peer\n")
        self.git("add", "shared")
        self.git("commit", "-qm", "peer")
        self.write("shared", b"own\n")
        self.call("commit", ticket, "-m", "conflict", fails=True)
        self.assertEqual(self.git("show", "HEAD:shared"), b"peer\n")
        self.assertEqual((self.repo / "shared").read_bytes(), b"own\n")

    def test_waits_for_existing_git_lock_and_respects_signing(self) -> None:
        self.seed()
        self.write("other", b"wait\n")
        ticket = self.preview("--", "other")
        self.git("config", "commit.gpgSign", "true")
        self.git("config", "gpg.program", "nonexistent-fibo-gpg")
        self.call("commit", ticket, "-m", "needs signing", fails=True)
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), b"1\n")
        self.git("config", "commit.gpgSign", "false")
        lock = self.repo / ".git/index.lock"
        lock.write_bytes(b"peer")
        process = self.start("commit", ticket, "-m", "after peer")
        try:
            with self.assertRaises(subprocess.TimeoutExpired):
                process.wait(timeout=0.7)
            self.assertEqual(lock.read_bytes(), b"peer")
        finally:
            lock.unlink(missing_ok=True)
            output = process.communicate(timeout=30)
        self.assertEqual(process.returncode, 0, output)
        self.assertEqual(self.git("show", "HEAD:other"), b"wait\n")

    def test_concurrent_worktree_change_and_staged_overlap(self) -> None:
        self.seed()
        head = self.git("rev-parse", "HEAD")
        self.write("shared", b"own\ntwo\nthree\nfour\n")
        ticket = self.preview("--", "shared")
        self.write("shared", b"someone else\ntwo\nthree\nfour\n")
        self.call("commit", ticket, "-m", "stale", fails=True)
        self.git("add", "--", "shared")
        self.write("shared", b"own\ntwo\nthree\nfour\n")
        before = (self.repo / ".git/index").read_bytes()
        self.call("commit", ticket, "-m", "overlap", fails=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual((self.repo / ".git/index").read_bytes(), before)
        self.assertFalse((self.repo / ".git/index.lock").exists())

    def test_preview_freezes_scope_and_preserves_later_edits(self) -> None:
        self.seed()
        self.write("shared", b"one\nTWO\nthree\nfour\n")
        ticket = self.preview("--", "shared")
        self.write("shared", b"one\nTWO\nthree\nFOUR\n")
        self.write("other", b"someone\n")
        self.git("add", "--", "other")
        self.call("commit", ticket, "-m", "selected")
        self.assertEqual(self.git("show", "HEAD:shared"), b"one\nTWO\nthree\nfour\n")
        self.assertEqual(self.git("status", "--porcelain"), b"M  other\n M shared\n")

    def test_new_binary_literal_path_delete_and_initial(self) -> None:
        self.write("name [a] 文", b"\x00body\xff")
        self.write("name a 文", b"excluded")
        ticket = self.preview("--", "name [a] 文")
        self.call("commit", ticket, "-m", "first")
        self.assertEqual(self.git("show", "HEAD:name [a] 文"), b"\x00body\xff")
        self.assertEqual(self.git("ls-files", "-z"), "name [a] 文\0".encode())
        (self.repo / "name [a] 文").rename(self.repo / "-renamed")
        ticket = self.preview("--", "name [a] 文", "-renamed")
        self.call("commit", ticket, "-m", "rename")
        self.assertEqual(self.git("ls-files", "-z"), b"-renamed\0")
        self.assertEqual(self.git("show", "HEAD:-renamed"), b"\x00body\xff")

    def test_commit_setting_and_explicit_authorization(self) -> None:
        self.seed()
        self.write("other", b"committable\n")
        ticket = self.preview("--", "other")
        for setting in (None, "", "autocommit:false", "autocommit:yes", "autocommit:true\nautocommit:true"):
            if setting is None:
                self.config.unlink()
            else:
                self.config.write_text(setting)
            self.call("commit", ticket, "-m", "no", fails=True)
        self.call("commit", ticket, "-m", "yes", "--explicit")
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_denies_invented_patch_bulk_paths_and_ignored_files(self) -> None:
        self.seed()
        self.write(".gitignore", b"ignore\n")
        self.write("ignore", b"private")
        self.call("preview", "--", "ignore", fails=True)
        self.call("preview", "--", ".", fails=True)
        (self.repo / "group").mkdir()
        self.write("group/file", b"inside")
        self.git("add", "group/file")
        self.git("commit", "-qm", "directory")
        shutil.rmtree(self.repo / "group")
        self.call("preview", "--", "group", fails=True)
        self.call("preview", fails=True)
        patch = self.root / "bad.patch"
        patch.write_bytes(b"--- a/other\n+++ b/other\n@@ -1 +1 @@\n-other\n+invented\n")
        self.call("preview", "--patch", str(patch), fails=True)
        self.assertEqual(self.git("diff", "--cached"), b"")

    def test_hook_rejection_or_scope_expansion_is_safe(self) -> None:
        self.seed()
        self.write("shared", b"own\n")
        self.write("other", b"foreign\n")
        ticket = self.preview("--", "shared")
        head = self.git("rev-parse", "HEAD")
        hook = self.repo / ".git/hooks/pre-commit"
        hook.parent.mkdir(exist_ok=True)
        for program in ("exit 1", "echo changed >other\ngit add -- other"):
            hook.write_bytes(f"#!/bin/sh\n{program}\n".encode())
            hook.chmod(0o755)
            self.call("commit", ticket, "-m", "must fail", fails=True)
            self.assertEqual(self.git("rev-parse", "HEAD"), head)
            self.assertFalse((self.repo / ".git/index.lock").exists())
            self.assertEqual(self.git("diff", "--cached"), b"")
            self.assertEqual((self.repo / "other").read_bytes(), b"foreign\n")
        hook.write_bytes(b'#!/bin/sh\nset -e\ntest "$(cat other)" = other\n'
                         b'test "$(git diff --cached --name-only)" = shared\n')
        self.call("commit", ticket, "-m", "verified")
        self.assertEqual((self.repo / "other").read_bytes(), b"foreign\n")
        self.assertEqual(self.git("show", "HEAD:other"), b"other\n")

    def test_last_moment_ref_race_never_overwrites_a_peer(self) -> None:
        self.seed()
        self.write("other", b"change\n")
        ticket = self.preview("--", "other")
        hook = self.repo / ".git/hooks/pre-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_bytes(b'#!/bin/sh\nset -e\npeer=$(git commit-tree HEAD^{tree} -p HEAD -m peer)\n'
                         b'git update-ref HEAD "$peer" HEAD\n')
        hook.chmod(0o755)
        self.call("commit", ticket, "-m", "losing writer", fails=True)
        self.assertEqual(self.git("log", "-1", "--format=%s"), b"peer\n")
        self.assertEqual(self.git("diff", "--cached"), b"")
        self.assertFalse((self.repo / ".git/index.lock").exists())
        hook.unlink()
        self.call("commit", ticket, "-m", "retry")
        self.assertEqual(self.git("log", "-2", "--format=%s"), b"retry\npeer\n")

    def test_linked_worktree_and_message_hook(self) -> None:
        self.seed()
        main = self.repo
        initial = self.git("rev-parse", "HEAD")
        linked = self.root / "linked"
        self.git("worktree", "add", "-qb", "agent", str(linked))
        self.repo = linked
        self.git("config", "core.hooksPath", "checks")
        hooks = linked / "checks"
        hooks.mkdir()
        hook = hooks / "commit-msg"
        hook.write_bytes(b'#!/bin/sh\necho reviewed >> "$1"\n')
        hook.chmod(0o755)
        self.write("other", b"own\n")
        ticket = self.preview("--", "other")
        self.call("commit", ticket, "-m", "linked")
        self.assertEqual(self.git("log", "-1", "--pretty=%B").strip(), b"linked\nreviewed")
        self.assertEqual(self.git("diff", "--cached"), b"")
        self.repo = main
        self.assertEqual(self.git("rev-parse", "HEAD"), initial)
        self.assertEqual(self.git("status", "--porcelain"), b"")

    def test_preexisting_merge_state_remains_intact(self) -> None:
        self.seed()
        self.write("other", b"change\n")
        ticket = self.preview("--", "other")
        head = self.git("rev-parse", "HEAD")
        marker = self.repo / ".git/MERGE_HEAD"
        marker.write_bytes(head)
        self.call("commit", ticket, "-m", "not a merge", fails=True)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(marker.read_bytes(), head)
        self.assertFalse((self.repo / ".git/index.lock").exists())


if __name__ == "__main__":
    unittest.main()
