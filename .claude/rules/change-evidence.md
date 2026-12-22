# Change evidence

Agent reports say what an agent claims it did. For risky code, the project also keeps evidence that a
machine can check again: one small record per change, checked by CI. This rule defines it. It applies
only in a project that has installed the check (see "Installing" below); without that, skip it.

## Tiers

The planner sets the tier before any edit and states it in the plan.

- **high**: the change touches a file that matches a glob in the project's high-risk paths file
  (default `.claude/evidence/high-risk-paths`, one glob per line, `#` for comments). The project writes
  that list: for example auth, access checks, audit, billing, patient or customer data exports, and
  certified or regulated code. This repo ships no list; it is project-specific.
- **normal**: everything else. Agent reports and the usual review passes are enough. No record.

If a high-risk file first comes into scope partway through, stop, move the tier to high, and restart the
flow below from the gate step. Stash the edits made so far; do not commit them before the red commit.

## The high-tier flow

1. `qa-gate-designer` writes the failing tests and creates the evidence record.
2. `commit` commits the tests and the record alone, before any implementation. This is the **red
   commit**. It must change no high-risk file.
3. `developer` implements, then fills in the red commit SHA and the green output.
4. Review passes and `qa-verifier` (or `verifier`) run as usual and also run the evidence check.
5. `pr-preparer` runs the evidence check and puts the record path and the metrics in the PR body.

In CI, the check reruns the gate command at the red commit (it must fail) and at the head (it must pass),
so the red-then-green claim does not rest on an agent's word.

## The record

One Markdown file per change at `docs/change-evidence/<task-id>.md` (the project may choose another
folder). A change creates or edits only its own record, never another change's record. Fields:

```
# Change evidence: <task id>

Task: <task id>
Tier: high
Gate command: <one shell command that runs the new gate tests>
Red commit: <full 40-character SHA>

## Scope
- <every file the change adds, edits, renames or deletes, record included>

## Red output
<last lines of the gate command's output at the red commit>

## Green output
<last lines of the gate command's output at the head>
```

Who writes what. Each part has one writer:

| Part | Writer |
|---|---|
| Task, Tier, Gate command, Scope, Red output | `qa-gate-designer` |
| Red commit, Green output | `developer` |

A file the developer needs that is not in Scope goes back to the planner; `qa-gate-designer` adds it.
The record holds no secrets, credentials or personal data; output tails are trimmed of them before writing.
Review verdicts are not copied into the record; they stay in the agents' reports and the PR body.

## Metrics

Every PR from this flow, high or normal, carries one line in its body so the workflow's cost and catch rate
can be measured later:

```
Metrics: elapsed <minutes> min, tool uses <N>, review rounds <N>, verifier defects <N>
```

Count tool uses as `usage-counts.md` says. Record what was observed; write `unknown` for a figure not seen.

## What the check proves, and what it does not

It proves: a record exists for a high-tier change; every changed file is in Scope; the red commit is in
the PR, before the implementation, and changes no high-risk file; and (in CI) the gate fails at the red
commit and passes at the head.

It does not prove the gate fails for the right reason, or that the tests cover the behaviour well. That
stays with `qa-gate-designer`'s fail-first check and the review passes. A rebase changes the red commit's
SHA; update the record after one.

## Installing

Copy `docs/proposed/check_evidence.py` and `docs/proposed/evidence-check.yml` into the project (see the
comments at the top of each), and write the high-risk paths file. The workflow uses `pull_request`, never
`pull_request_target`, because it runs the PR's own gate command. It loads the script and the high-risk
paths file from the base branch, so a PR cannot loosen its own check; make the code owners of both files
the people who own the risky code. On `pull_request` the workflow file itself comes from the PR, so also
code-own `.github/workflows/`, require their review, and make the job a required check (or an organization
required workflow, which a PR cannot edit). Give the setup step no secrets: it runs the PR's code.
