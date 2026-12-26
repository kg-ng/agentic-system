---
paths:
  - "src/**"
  - "lib/**"
  - "app/**"
  - "components/**"
  - "scripts/**"
  - "tests/**"
  - ".claude/hooks/**"
  - "services/**"
---

# Design Principles

Apply to every code change. Size limits live in `anti-bloat.md`; do not restate them here.
A reviewer cites the principle by name when flagging a breach.

## General
- **KISS.** Pick the simplest design that meets the task. Cleverness needs a written reason.
- **DRY.** One source of truth per piece of knowledge (a rule, a constant, a schema).
  Duplicate code that is only coincidentally alike is not a breach; merge only when both
  copies would change for the same reason. Rule of thumb: tolerate two, extract at three.
- **DAMP in tests.** Tests favour readable, self-contained setup over shared helpers.
  A reader should see arrange, act and assert in one place. Extract only noise, not meaning.
- **YAGNI.** Build what a current task needs. No hook, option or layer "for later".
  Distributed-systems patterns are the same.
- **SOLID.** Detail and examples: `.claude/skills/references/solid-principles.md`.
  Review for single responsibility and dependency direction first; the rest as they apply.
- **Single writer.** One component writes each piece of shared state. Everything else, agents
  included, reads it or asks the owner of that state through its interface. No second write
  path, not even "just this once" in a script or test helper.
- **Deep interfaces.** Expose few operations that each do a whole job. If callers must run steps in
  a set order, move that order behind one operation so no caller can get it wrong.
- **Enforced boundaries.** When layers may not import each other, check it with the project's lint
  rule or a test. A boundary that is only written down gets crossed.
- **Contract first.** Define the versioned contract between two sides before either is coded.
  Every route declares its auth. A contract change is a version bump plus a consumer check,
  never a silent edit.

## Choosing patterns
- Follow the codebase's existing pattern first.
- Use a named pattern only when the current task has the problem it solves. Combining
  patterns is fine when each one passes that test.
- Backend: a repository or adapter for a real second data source or test seam; a queue when
  work must survive or be decoupled from the request; a circuit breaker only at a network call.
- Frontend: shared context or a store when passing props through layers actually hurts, never
  a second state library; compound components when callers need to rearrange the parts.

## Checks before you finish
- Can a new reader find the single place that owns each fact?
- Is there code, a parameter or a layer that no current caller uses? Delete it.
- Did the change add a second writer or an unversioned message shape? Stop and raise it.
- Does the change cross a service boundary? Check contract, retries, idempotency and failure
  handling (see the `event-driven-architecture-advisor` agent for queues and events).
