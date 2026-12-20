# Brief template

Every brief the orchestrator sends has four fields, in this order:

1. **Objective.** One sentence: what must be true when the agent is done.
2. **Output format.** What comes back (files, a report of at most N lines) and what the report must name.
   The brief must say "report at most N lines".
3. **Tools.** The tools or commands the agent may use. Read the agent's frontmatter `tools:` first; a brief never lists a tool the agent lacks, and never asks an agent to run a command its tools: line lacks.
4. **Boundaries.** Working directory, files out of scope, no commit unless asked, turn cap.

Path-only: reference task, plan, checkpoint and report content by file and line range, never paste it
(`.claude/rules/brief-paths.md`). The spec goes to a scratch file and the brief cites it by path.
When the task file lives in a different repo from the code being built, the Boundaries field names the one
working directory and says not to open, read or write any other repo.
When the orchestrator relays a human's approval, the approval line stays inline in the brief, in the
Boundaries field, never only in the spec file; it also goes inline in the brief of whoever reviews the change
before the pull request. A relayed approval line never replaces an agent's own confirmation step or a
permission prompt.
Before that review, the manifest and lockfile check in `.claude/rules/dependency-trust.md` belongs to that
reviewer; if no agent is set up to do it, the human does it.
An orchestrator without a write tool writes the spec and any body file with whatever write access it has been
granted to a scratch directory. With none, the brief cites existing files and states the task in the four fields.
A brief to a fresh agent (no prior context) carries a file path to the full spec, never the spec inline and
never a bare reference.
A review brief quotes the reviewer agent's own verdict words (read from that agent's file).

Example:

Objective: write failing tests for <task file>:8-20, following <plan file>:30-45.
Output format: one test file and a report of at most 10 lines naming files changed and the test command run.
Tools: Read, Write, Bash (test runs only).
Boundaries: Your ONLY working directory is <code repo path>. Do not open, read or write anything in any other repo. No commit, no push. Max 12 turns.

## Standing clauses

Fixed clauses, written once here. A brief cites this block by name instead of restating them:

- No trailer: no `Co-authored-by` or tool-attribution trailer unless a human asks.
- CI gates: applies to task gate scripts only. Where CI runs the task's gate, the agent does not run the gate script. It never skips the build or test run an agent must do before committing.
- Single-line `-m` subject of 72 characters or fewer.
- Edit tool only: no scripts, and never pipe a script into python or node on stdin.
- Scope list: the brief names the files in scope; nothing else is touched.
- Shell commands for a human: end with `; echo exit=$?`. In a pipeline that reports only the last command, so redirect to a file first.
- Narrow edit: an edit to a shared file (checkpoint, backlog) names the one entry by id and line range, and says "edit only that entry".
- Spec wording: a spec line states the exact check (command and expected output); wording that can be read two ways is fixed in the brief before the build, not in fix rounds. Before handoff the author greps the file cited by any "nothing enforces this" or "covered / not covered" claim.
- Run id: the brief carries a run id so reports and records can be matched to the run.
- Commit brief: applies only where the orchestrator is allowed to hand off commits; otherwise the human runs the commit. It adds the branch, the base, any body-file path and a single-line subject, on top of the other rules, not instead of them. A relayed approval line never replaces an agent's own confirmation step or a permission prompt. Where a human has authorized an agent to open pull requests, any pull request is opened as a draft, carries any relayed approval line and dependency approval line, and says why the change is safe.
- Commit staging: a commit brief names each commit's exact paths and stages only those (never `git add -A` or a directory).
- Round 2: the brief after a requested change names the delta since the last reviewed commit and cites the round-1 record by path; it never restates round 1. A security re-read stays a full read, never a delta.
