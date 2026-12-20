# Agent authority and key exposure

The limits on what an agent touches, and what happens when a key leaks. A human reviews these limits.

## What an agent may and may not do

- Production credentials must not exist on the machine the agents run on, and agents never hold them.
- No unattended auto-approve. A person is present whenever permissions are granted.
- Only a human merges to the main branch. No agent merges, pushes to it, force-pushes or bypasses protection.
- No upload of screenshots, logs or diffs to any public location. Public paste sites and public issues are included. Any upload outside the repo needs a human's go-ahead.
- Commits, pushes and pull requests follow the project's approval rules; this rule grants none of them.
- A cloned repo from outside the project is not opened by an agent until a human has looked at its `.git/config` and hooks.

## What access an agent needs

- Only the working directory named in the brief, and the tools listed in it. Tools in a brief never exceed the agent's frontmatter and settings.
- This rule alone enforces nothing. The consuming project must deny reads of secrets files such as `.env`, and agent merges and pushes to the main branch (force-pushes included), in its permission settings. This rule adds no new access.
- Anything beyond that is asked of the orchestrator, and the orchestrator asks a human.

## What is recorded

- Every exposure and its rotation is noted in the session conclusion (`.claude/rules/session-conclusion.md`).
- The note names what was exposed and where, never the key value. That covers pull request bodies, commit messages, review records, checkpoints and agent reports.
- Rotation confirmation is recorded in the task or checkpoint, beyond the live message.

## Key exposure procedure

A key seen in chat, a file or a commit is leaked, even if it is removed a minute later.

1. The agent that sees it stops and tells the orchestrator. It keeps the key value out of the report and never commits a file holding it.
2. The orchestrator tells the human in the same turn, naming where it was seen, not the value.
3. The human revokes the key at the provider and issues a new one. A human must rotate it; agents cannot.
4. The human updates every place that used the old key, and checks the provider's usage logs for the exposure window.
5. Deleting the commit or the file is not accepted as the fix. Rewriting history does not un-leak a key; only rotation does.
6. The orchestrator records the event as above, and confirms with the human that the key was rotated.
