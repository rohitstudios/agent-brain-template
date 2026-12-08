#!/usr/bin/env python3
"""Unit tests for brain_guard.py and gen_team.py."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import brain_guard  # noqa: E402
import gen_team  # noqa: E402


class TestArchiveDiffMoveVsRemoval(unittest.TestCase):
    def test_line_moved_within_same_fact_file_passes(self):
        diff = "\n".join([
            "diff --git a/facts/tech.md b/facts/tech.md",
            "--- a/facts/tech.md",
            "+++ b/facts/tech.md",
            "@@ -4,1 +3,0 @@",
            "-- [2026-10-10] [tech] Uses a standing desk — source: Alex",
            "@@ -8,0 +8,1 @@",
            "+- [2026-10-10] [tech] Uses a standing desk — source: Alex",
        ])
        rep = brain_guard.Report()
        brain_guard.check_archive_diff(rep, diff)
        self.assertEqual(rep.fails, [])

    def test_line_removed_without_archive_or_readd_fails(self):
        diff = "\n".join([
            "diff --git a/facts/tech.md b/facts/tech.md",
            "--- a/facts/tech.md",
            "+++ b/facts/tech.md",
            "@@ -4,1 +3,0 @@",
            "-- [2026-10-10] [tech] Uses a standing desk — source: Alex",
        ])
        rep = brain_guard.Report()
        brain_guard.check_archive_diff(rep, diff)
        self.assertEqual(rep.fails, [("facts/tech.md", 0, "line-removed-without-archive-copy")])

    def test_line_moved_to_archive_superseded_passes(self):
        diff = "\n".join([
            "diff --git a/facts/tech.md b/facts/tech.md",
            "--- a/facts/tech.md",
            "+++ b/facts/tech.md",
            "@@ -4,1 +4,1 @@",
            "-- [2026-10-10] [tech] Uses a standing desk — source: Alex",
            "+- [2026-11-10] [tech] Uses an adjustable desk (replaces 2026-10-10) — source: Alex",
            "diff --git a/archive/superseded/tech.md b/archive/superseded/tech.md",
            "--- a/archive/superseded/tech.md",
            "+++ b/archive/superseded/tech.md",
            "@@ -3,0 +3,1 @@",
            "+- [2026-10-10] [tech] Uses a standing desk — source: Alex — superseded 2026-11-10: upgraded desk",
        ])
        rep = brain_guard.Report()
        brain_guard.check_archive_diff(rep, diff)
        self.assertEqual(rep.fails, [])

    def test_duplicate_removal_with_single_readd_flags_second_removal(self):
        diff = "\n".join([
            "diff --git a/decisions.md b/decisions.md",
            "--- a/decisions.md",
            "+++ b/decisions.md",
            "@@ -5,2 +5,0 @@",
            "-- [2026-10-01] Keep logs concise — source: Alex",
            "-- [2026-10-01] Keep logs concise — source: Alex",
            "@@ -10,0 +9,1 @@",
            "+- [2026-10-01] Keep logs concise — source: Alex",
        ])
        rep = brain_guard.Report()
        brain_guard.check_archive_diff(rep, diff)
        self.assertEqual(rep.fails, [("decisions.md", 0, "line-removed-without-archive-copy")])


class TestGitProposedMoveIntegration(unittest.TestCase):
    def _git(self, cwd, *args):
        res = subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
        )
        return res.stdout

    def test_git_proposed_branch_reordering_fact_line_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self._git(repo, "init", "-b", "main")
            self._git(repo, "config", "user.name", "Test Bot")
            self._git(repo, "config", "user.email", "test@example.com")
            (repo / "facts").mkdir()
            fact_file = repo / "facts" / "tech.md"
            fact_file.write_text(
                "# tech\n\n"
                "- [2026-10-10] [tech] Line A — source: Alex\n"
                "- [2026-10-11] [tech] Line B — source: Alex\n",
                encoding="utf-8",
            )
            self._git(repo, "add", ".")
            self._git(repo, "commit", "-m", "init")
            self._git(repo, "checkout", "-b", "proposed/2026-11-01-builder-reorder")
            fact_file.write_text(
                "# tech\n\n"
                "- [2026-10-11] [tech] Line B — source: Alex\n"
                "- [2026-10-10] [tech] Line A — source: Alex\n",
                encoding="utf-8",
            )
            self._git(repo, "add", ".")
            self._git(repo, "commit", "-m", "reorder lines")
            rep = brain_guard.Report()
            brain_guard.check_diff(rep, repo, "main")
            self.assertEqual(rep.fails, [])


class TestScannersAndRepoHealth(unittest.TestCase):
    def test_secret_and_pii_detection(self):
        rep = brain_guard.Report()
        fake_sk = "sk-" + "a" * 24
        fake_pem = "-----BEGIN RSA " + "PRIVATE KEY-----"
        sample = f"token: {fake_sk}\n{fake_pem}\n123 Main Street\n"
        brain_guard.scan_text(rep, "facts/tech.md", sample)
        rules = {r[2] for r in rep.fails}
        self.assertIn("secret:api-key", rules)
        self.assertIn("secret:private-key", rules)
        self.assertIn("pii:street-address", rules)

    def test_repo_passes_brain_guard_and_gen_team_check(self):
        rep = brain_guard.Report()
        brain_guard.check_tree(rep, REPO_ROOT, brain_guard.tracked_files(REPO_ROOT))
        self.assertEqual(rep.fails, [])
        self.assertEqual(rep.warns, [])
        expected_team = gen_team.build(REPO_ROOT)
        actual_team = (REPO_ROOT / "TEAM.md").read_text(encoding="utf-8")
        self.assertEqual(actual_team, expected_team)


if __name__ == "__main__":
    unittest.main()
