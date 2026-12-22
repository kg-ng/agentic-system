#!/usr/bin/env python3
"""Check the change-evidence record for a high-tier change (see .claude/rules/change-evidence.md).

Copy this file into the consuming project, for example to scripts/check_evidence.py. Standard library only.

  python3 check_evidence.py --base origin/main --head HEAD [--run-gates]

Exit 0: no high-risk file changed, or the record checks out. Exit 1: a check failed. Exit 2: bad setup.
--run-gates reruns the record's gate command at the red commit (must fail) and at the head (must pass).
It runs a command written in the PR, so use it only where CI already runs the PR's own code.
"""
import argparse
import fnmatch
import re
import subprocess
import sys
import tempfile

FIELDS = ("Task", "Tier", "Gate command", "Red commit")
REQUIRED_SECTIONS = ("Scope", "Red output", "Green output")
SHA = re.compile(r"[0-9a-f]{40}")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def load_globs(path: str) -> list[str]:
    with open(path, encoding="utf-8") as f:
        lines = (line.strip() for line in f)
        return [line for line in lines if line and not line.startswith("#")]


def is_high_risk(path: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, g) for g in globs)


def changed_files(base: str, head: str) -> list[str]:
    out = git("diff", "--name-only", "--no-renames", f"{base}...{head}")
    return [line for line in out.splitlines() if line]


def parse_record(text: str) -> tuple[dict[str, str], dict[str, list[str]]]:
    fields: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
        elif ": " in line:
            key, value = line.split(": ", 1)
            if key in FIELDS:
                fields[key] = value.strip()
    return fields, sections


def scope_of(sections: dict[str, list[str]]) -> set[str]:
    items = (line.strip() for line in sections.get("Scope", []))
    return {line[2:].strip() for line in items if line.startswith("- ")}


def check_fields(fields: dict[str, str], sections: dict[str, list[str]]) -> list[str]:
    errors = [f"record is missing field '{k}'" for k in FIELDS if not fields.get(k)]
    for name in REQUIRED_SECTIONS:
        if not any(line.strip() for line in sections.get(name, [])):
            errors.append(f"record section '{name}' is missing or empty")
    if fields.get("Tier") and fields["Tier"] != "high":
        errors.append("record Tier must be 'high' for a change to high-risk files")
    if fields.get("Red commit") and not SHA.fullmatch(fields["Red commit"]):
        errors.append("Red commit must be a full 40-character lowercase SHA")
    return errors


def check_red_commit(red: str, base: str, head: str, globs: list[str]) -> list[str]:
    fork = git("merge-base", base, head).strip()
    if red not in git("rev-list", f"{fork}..{head}").split():
        return [f"red commit {red[:12]} is not a commit of this change ({fork[:12]}..head)"]
    red_files = [f for f in git("diff", "--name-only", "--no-renames", fork, red).splitlines() if f]
    if not red_files:
        return ["red commit changes nothing since the fork point"]
    risky = [f for f in red_files if is_high_risk(f, globs)]
    return [f"red commit already changes high-risk file {f}" for f in risky]


def run_at(commit: str, command: str, timeout: int) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        git("worktree", "add", "--detach", tmp, commit)
        try:
            return subprocess.run(command, shell=True, cwd=tmp, timeout=timeout).returncode
        finally:
            git("worktree", "remove", "--force", tmp)


def check_gates(red: str, head: str, command: str, timeout: int) -> list[str]:
    errors = []
    if run_at(red, command, timeout) == 0:
        errors.append("gate command passes at the red commit; it must fail there")
    if run_at(git("rev-parse", head).strip(), command, timeout) != 0:
        errors.append("gate command fails at the head; it must pass there")
    return errors


def find_record(changed: list[str], records_dir: str) -> tuple[str | None, list[str]]:
    prefix = records_dir.rstrip("/") + "/"
    records = [f for f in changed if f.startswith(prefix) and f.endswith(".md")]
    if len(records) != 1:
        found = ", ".join(records) or "none"
        return None, [f"expected exactly one changed record under {prefix}, found: {found}"]
    return records[0], []


def check(args: argparse.Namespace) -> list[str]:
    globs = load_globs(args.paths_file)
    changed = changed_files(args.base, args.head)
    if not any(is_high_risk(f, globs) for f in changed):
        print("No high-risk file changed; no evidence record needed.")
        return []
    record, errors = find_record(changed, args.records_dir)
    if record is None:
        return errors
    try:
        text = git("show", f"{args.head}:{record}")
    except subprocess.CalledProcessError:
        return [f"record {record} was deleted; a change must keep its own record"]
    fields, sections = parse_record(text)
    errors = check_fields(fields, sections)
    errors += [f"{f} changed but is not in the record's Scope" for f in changed if f not in scope_of(sections)]
    if errors:
        return errors
    errors = check_red_commit(fields["Red commit"], args.base, args.head, globs)
    if not errors and args.run_gates:
        errors = check_gates(fields["Red commit"], args.head, fields["Gate command"], args.gate_timeout)
    return errors


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--base", required=True, help="the branch the change merges into, e.g. origin/main")
    p.add_argument("--head", default="HEAD")
    p.add_argument("--paths-file", default=".claude/evidence/high-risk-paths")
    p.add_argument("--records-dir", default="docs/change-evidence")
    p.add_argument("--run-gates", action="store_true")
    p.add_argument("--gate-timeout", type=int, default=900, help="seconds per gate run")
    args = p.parse_args()
    try:
        errors = check(args)
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        print(f"SETUP ERROR: {e}", file=sys.stderr)
        return 2
    for e in errors:
        print(f"FAIL: {e}")
    if not errors:
        print("PASS: change evidence checks out.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
