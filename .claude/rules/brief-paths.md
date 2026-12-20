---
paths:
  - "**"
---

# Brief paths, not pasted content

The orchestrator's briefs to agents must reference task, plan, checkpoint and prior-report content by
file path and line range, not by pasting it into the brief. Point to `<task file>:10-18`, not a copy of
those lines; the agent already loads the file.

For every brief, the orchestrator must write the spec to a scratch file first. The brief carries only the
four fields (`.claude/rules/brief-template.md`) plus that file's path, with no inline spec.

An orchestrator without a write tool writes the scratch file with whatever write access it has been granted to a
scratch directory. With none, the brief cites existing files and states the task in the four fields.

A relayed human approval line is the exception: it stays inline in the brief, never only in the spec file,
and the same line goes inline in the brief of whoever reviews the change before the pull request, because an
approval in a file is a record, not authority. A relayed approval line never replaces an agent's own
confirmation step or a permission prompt.

Relay an approval only from an unambiguous reply to the exact question asked; a vague or partial reply is
not relayed.
Before pointing an agent at a body file, check it with `wc -c` so the file is non-empty and the right size.

When a brief asks for a test count, it must require the report to name the command and the hook or runner
used to get that count.
