"""Tests for check_evidence.py. Standard library only: python3 docs/proposed/test_check_evidence.py"""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_evidence.py")
GATE = "python3 gate_test.py"
GATE_TEST = "import sys\nsys.exit(0 if 'fixed' in open('src/auth/login.py').read() else 1)\n"


def record(sha: str, scope: list[str]) -> str:
    items = "\n".join(f"- {p}" for p in scope)
    return (
        f"# Change evidence: T-1\n\nTask: T-1\nTier: high\nGate command: {GATE}\nRed commit: {sha}\n\n"
        f"## Scope\n{items}\n\n## Red output\nFAILED gate_test\n\n## Green output\nPASSED gate_test\n"
    )


class EvidenceCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.dir = tempfile.TemporaryDirectory()
        self.repo = self.dir.name
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        self.write(".claude/evidence/high-risk-paths", "# auth is risky\nsrc/auth/*\n")
        self.write("src/auth/login.py", "broken\n")
        self.write("README.md", "hello\n")
        self.commit("base")
        self.git("checkout", "-q", "-b", "change")

    def tearDown(self) -> None:
        self.dir.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout

    def write(self, path: str, text: str) -> None:
        full = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)

    def commit(self, message: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def check(self, *extra: str) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, SCRIPT, "--base", "main", "--head", "HEAD", *extra]
        return subprocess.run(cmd, cwd=self.repo, capture_output=True, text=True)

    def red_then_green(self, scope: list[str] | None = None) -> str:
        scope = scope or ["gate_test.py", "src/auth/login.py", "docs/change-evidence/T-1.md"]
        self.write("gate_test.py", GATE_TEST)
        self.write("docs/change-evidence/T-1.md", record("0" * 40, scope))
        red = self.commit("test: red")
        self.write("src/auth/login.py", "fixed\n")
        self.write("docs/change-evidence/T-1.md", record(red, scope))
        self.commit("feat: green")
        return red

    def test_change_without_high_risk_files_needs_no_record(self) -> None:
        self.write("README.md", "changed\n")
        self.commit("docs")
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("no evidence record needed", result.stdout)

    def test_high_risk_change_without_record_fails(self) -> None:
        self.write("src/auth/login.py", "fixed\n")
        self.commit("feat")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("expected exactly one changed record", result.stdout)

    def test_red_then_green_change_passes_with_gates(self) -> None:
        self.red_then_green()
        result = self.check("--run-gates")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_file_outside_scope_fails(self) -> None:
        self.red_then_green(scope=["gate_test.py", "docs/change-evidence/T-1.md"])
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("src/auth/login.py changed but is not in the record's Scope", result.stdout)

    def test_red_commit_that_already_changes_risky_code_fails(self) -> None:
        scope = ["gate_test.py", "src/auth/login.py", "docs/change-evidence/T-1.md"]
        self.write("gate_test.py", GATE_TEST)
        self.write("src/auth/login.py", "fixed\n")
        red = self.commit("test and fix together")
        self.write("docs/change-evidence/T-1.md", record(red, scope))
        self.commit("record")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("red commit already changes high-risk file src/auth/login.py", result.stdout)

    def test_gate_that_passes_at_red_commit_fails(self) -> None:
        scope = ["gate_test.py", "src/auth/login.py", "docs/change-evidence/T-1.md"]
        self.write("gate_test.py", "pass\n")
        red = self.commit("test: gate that cannot fail")
        self.write("src/auth/login.py", "fixed\n")
        self.write("docs/change-evidence/T-1.md", record(red, scope))
        self.commit("feat")
        result = self.check("--run-gates")
        self.assertEqual(result.returncode, 1)
        self.assertIn("passes at the red commit", result.stdout)

    def test_red_commit_from_outside_the_change_fails(self) -> None:
        base = self.git("rev-parse", "main").strip()
        scope = ["src/auth/login.py", "docs/change-evidence/T-1.md"]
        self.write("src/auth/login.py", "fixed\n")
        self.write("docs/change-evidence/T-1.md", record(base, scope))
        self.commit("feat")
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("is not a commit of this change", result.stdout)

    def test_editing_another_changes_record_fails(self) -> None:
        self.git("checkout", "-q", "main")
        self.write("docs/change-evidence/OLD-1.md", "old\n")
        self.commit("old record")
        self.git("checkout", "-q", "-b", "change2")
        self.write("docs/change-evidence/OLD-1.md", "rewritten\n")
        self.red_then_green()
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("expected exactly one changed record", result.stdout)


if __name__ == "__main__":
    unittest.main()
