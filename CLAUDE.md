# Agentic System

## Overview
This repo is a **generic, reusable multi-agent engineering platform**: a
set of agents, skills, and instructions covering both backend
platform engineering (code review, security remediation, architecture
governance, DevSecOps gating, event-driven design, heavy ETL/data
pipelines, agentic-AI-specific security) and frontend engineering
(React/Next.js design-system work, content sync, hydration/SSR safety,
accessibility, performance). It's designed to be dropped into (or
referenced from) other projects as a starting point for an agentic
engineering workflow — it contains no project-specific business logic.

It is deliberately generic: it does not encode any particular company's
architecture, domain model, or proprietary systems. Every agent/skill here
should read as applicable to "a" project of that kind, not "the" specific
project it may have been inspired by.

## Structure
```
.claude/agents/         agent definitions (*.md)
.claude/skills/         reusable skill references (*/SKILL.md)
.claude/skills/references/  supporting detail docs (testing patterns, security checklist)
.claude/rules/   path-scoped rules applied automatically
```

## Agents

### Orchestration
- `planner` — entry point. Understands intent, presents plan options,
  delegates to the agents below, gates commits/pushes behind explicit
  approval. Start here for anything spanning multiple agents.

### Backend / platform
- `code-reviewer` — multi-axis PR review (correctness, security,
  performance, maintainability, tests).
- `security-remediator` — triages security-scan findings and proposes
  remediations; PRs/issues only after human approval.
- `architecture-governance` — reviews architectural consistency, drafts/
  maintains ADRs.
- `devsecops-pipeline` — orchestrates CI/CD security gates end-to-end.
- `event-driven-architecture-advisor` — reviews event/queue-based
  integration design (idempotency, DLQs, ordering, replay).
- `ai-architecture-advisor` — reviews AI/LLM/agent feature design: workflow
  pattern fit, memory architecture, and the production system around the core
  AI service (gateway, rate limiting, caching, queues, resilience, autoscaling,
  observability). See `ai-system-architecture` skill.
- `data-etl-agent` — designs/reviews heavy ETL and document-processing
  pipelines (PDF/Excel/CSV).
- `agentic-ai-security-reviewer` — read-only audit of agents/skills/pipelines for
  agent-specific security risks (excessive agency, lethal-trifecta capability
  combinations, missing human-in-the-loop gates, prompt-injection surface).
- `mcp-tool-auditor` — read-only go/no-go vetting of a new MCP server or external
  tool before it's wired into the system (publisher trust, tool-description
  integrity, permission scope).

### Frontend
- `frontend-designer` — design-system/visual work. No content changes.
- `content-editor` — data-driven content sync. No styling changes.
- `qa-reviewer` — read-only hydration/SSR/runtime safety review.
- `accessibility-reviewer` — read-only WCAG 2.2 accessibility audit.
- `performance-reviewer` — read-only Core Web Vitals/bundle-size audit.

### Backend / platform — deeper review & delivery set
- `alignment` — classifies a task as patch/systemic/architectural before planning.
- `bug-hunter` — catches silent runtime bugs that pass type-checking and tests.
- `business-analyst` — value/scope/domain-fit reviewer for proposed changes.
- `cost-analyst` — infra/cloud cost risk reviewer for proposed designs.
- `security-analyst` — auth/network/data-exposure risk reviewer for proposed designs
  (distinct from `security-remediator`, which fixes scan findings after the fact).
- `owasp-auditor` — read-only OWASP Top 10:2025 audit of an existing web codebase.
- `solid-reviewer` / `solid-implementer` — finds and fixes SOLID principle violations.
- `infra-stack` — adds/modifies infrastructure-as-code stacks and routes; never deploys, applies or destroys.
- `test-writer` — writes unit and infra tests after implementation.
- `incident` — read-only incident triage from error signals/logs.
- `merge-conflict` — resolves git merge conflicts without regressions.
- `agent-builder` — drafts new agents/skills/instructions for this system itself
  for human review, researching the web first (see Meta below).
- `qa-gate-designer` — writes the test gates for a ticket's acceptance criteria
  before implementation starts; owns the repo's standing definition-of-done.
  Never writes implementation code.
- `qa-verifier` — independently re-runs every gate after implementation and any
  cross-review, probes for breakage the gates didn't cover, reports evidence.
  Never edits code. Forms an evaluator-optimizer pair with `qa-gate-designer` —
  the same agent must never play both roles on one ticket.
- `constants-checker` — read-only audit for constants hygiene (hardcoded
  literals that should be named constants, duplicate constant values,
  wrong-file placement). Distinct from `code-reviewer`/`bloat-reviewer`.

### Shared
- `commit` — stages and commits approved changes with Conventional
  Commits messages. Never pushes.
- `pr-preparer` — read-only pre-PR gate checklist + PR description draft.
- `docs-writer` — keeps README/instructions/agent/skill docs in sync.
- `bloat-reviewer` — read-only audit for unnecessary code/dependency/
  abstraction growth (oversized files, dead code, speculative additions,
  scope creep), enforcing `anti-bloat.md` as an active review
  pass.
- `rubber-duck` — generic adversarial logic reviewer, no domain bias.
- `developer` — builds one task end to end (frontend and backend) on a branch, test
  first, in small steps. Never reviews its own work.
- `e2e-tester` — writes and runs browser tests of real user flows against a
  production-like build. Never edits application code.
- `verifier` — independent check after a change is built and reviewed: reruns every
  check, runs the whole suite and build, probes bad inputs. Never edits.
- `researcher` — read-only research on what leading projects and official docs
  currently recommend. Reports sources with dates; never edits.
- `pr-babysitter` — read-only watcher for one pull request: CI status, review
  comments, merge conflicts. Never pushes, comments, approves, merges or reruns.
- `token-optimizer` — read-only audit of agent and skill files for token waste.
  Returns ranked fixes with file and line; never edits.
- `learning-fixer` — session-end fixer. Turns a session's mistakes into proposed
  diffs for the agent, skill or rule that missed them. Never writes files.

## Skills
General engineering: `test-driven-development`,
`debugging-and-error-recovery`, `incremental-implementation`,
`code-review-and-quality`, `git-workflow-and-versioning`,
`documentation-and-adrs`, `planning-and-task-breakdown`,
`doubt-driven-development`, `security-and-hardening`,
`shipping-and-launch`, `caveman` (ultra-terse response mode),
`api-and-interface-design`, `spec-driven-development`,
`deprecation-and-migration`, `observability-and-instrumentation`,
`context-management` (recognizing "context rot", when to reset a session vs
continue, re-grounding from durable project/plan/checkpoint state instead of
replaying history, and bounded task scoping to avoid it in the first place).

AI/agent architecture: `ai-system-architecture` (agent workflow patterns —
prompt chaining, routing, parallelization, orchestrator-workers,
evaluator-optimizer, autonomous agents; the seven agent-memory types; and the
production system around a core AI service — gateway, rate limiting, caching,
queues, resilience, load balancing, autoscaling, AI-specific observability).
Paired with the `ai-architecture-advisor` agent.

Meta (agentic-system self-management): `multi-agent-review` (propose-critique-
revise loop with a tier gate), `adversarial-design-debate` (FOR/AGAINST design
review with a SKIP/LIGHT/FULL tier gate and business/cost/security rounds at
FULL tier), `compact-reports` (fixed short format for agent-to-planner reports
and delegation briefs — never for anything a human reads), `self-learning`
(continuous improvement loop that proposes fixes to the agent/skill/instruction
that missed a gap), `setup-agent-system`
(bootstrapping this platform into a new/existing project), `create-agent-or-skill`
(procedure for adding a new agent/skill/instructions file — includes a mandatory
web-research step; paired with the `agent-builder` agent), `verify-before-concluding`
(evidence discipline for audits and bulk edits: say what was read vs inferred,
read bodies before judging overlap, run the mechanical checks, review every diff).

Frontend: `frontend-hydration-safety` (SSR/hydration bug patterns + a
pre-ship checklist), `webapp-testing` (Playwright/browser-level testing
patterns), `accessibility-and-performance` (WCAG 2.2 + Core Web Vitals
checklist), `ui-design` (visual design rules: layout, spacing and type scales,
colour and contrast, design tokens, dark mode, avoiding the generic template look),
`ui-states-and-forms` (every state a screen can be in, and forms that validate well),
`ui-writing` (button labels, error messages, empty-state text, tone, no filler or hype),
`frontend-state-and-data` (where frontend state lives, and how to fetch, cache,
update optimistically and avoid race conditions).

Backend and design: `database-design` (relational schemas, safe migrations, indexes,
transactions and concurrency), `auth-and-sessions` (login, sessions, tokens,
authorisation, rate limiting, MFA and account recovery), `design-patterns` (lookup
table from a concrete design problem to a pattern, with when not to use it).

Data/ETL: `pdf-processing`, `spreadsheet-etl`, `data-pipeline-hardening`
(heavy ETL reliability patterns: idempotency, backpressure, dead-lettering,
observability).

Optional, stack-specific (load only if the project uses the stack): `iac-testing-aws-cdk`
(CDK snapshot/assertion test patterns, used by `test-writer`).

Agentic AI security: `agentic-ai-security` (OWASP LLM Top 10 + Agentic AI
threats, the "lethal trifecta", least-privilege tool scoping,
human-in-the-loop gates), `mcp-server-hardening` (MCP/tool supply-chain
vetting checklist), `observability-for-agents` (audit-trail/tracing
patterns for agent tool calls).

See `.claude/skills/references/` for supporting testing-patterns,
security-checklist, SOLID principles, and universal code-review checklist
detail docs.

## Working conventions
- Rules in `.claude/rules/*.md` apply automatically (those with `paths:`
  frontmatter only to matching files) — read them before editing:
  `component-conventions`, `anti-bloat`, `ci-workflow`, `design-principles`,
  `prior-art-and-licensing`, `agent-authority`, `dependency-trust`,
  `brief-template`, `brief-paths`, `usage-counts`, `gate-self-match`,
  `session-conclusion`, `change-evidence`.
- Never skip a review pass for a code change (see `planner`'s agent map).
- High-tier changes (files on the project's high-risk paths list) follow `change-evidence`: a
  tests-only red commit and an evidence record that CI checks (`docs/proposed/check_evidence.py`).
- Any new/changed agent, skill, or MCP/tool integration must pass `agentic-ai-security-reviewer` before it's considered done.
- Never commit/push without going through `commit`'s branch-check and
  build-gate steps.
- When adapting this platform into a specific project, keep project-
  specific business logic in the consuming repo's own data/config — don't
  let it leak back into these generic agent/skill definitions.
- Never hand-build a new agent/skill/instructions file from scratch — use
  `agent-builder` (backed by the `create-agent-or-skill` skill), which
  researches the web and returns a draft for a human to review before it is written.
- Apply `self-learning` at the close of significant tasks — drift between
  agents/skills and recurring defect classes get a proposed fix in the agent,
  skill, or instruction that missed them, applied after human approval.
