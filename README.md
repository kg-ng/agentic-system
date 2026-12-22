# agentic-system

A generic, reusable multi-agent engineering platform for Claude Code: agents,
skills, and rules for both backend platform engineering and
frontend engineering. Designed to be dropped into (or referenced from)
any project as a starting point for an agentic engineering workflow.

Contains **no proprietary or project-specific business logic** — every
agent and skill here is written to be applicable to "a" project of that
kind, not tied to any specific company's architecture or domain model.

## What's inside

```
.claude/agents/         43 agent definitions (planner, code review,
                         bloat-reviewer, alignment/bug-hunter/business-analyst/
                         cost-analyst/security-analyst design-review roles,
                         owasp-auditor (OWASP Top 10:2025 codebase audit),
                         SOLID reviewer + implementer, infra-stack, test-writer,
                         incident, merge-conflict, security remediation,
                         architecture governance, DevSecOps gating,
                         event-driven design, AI/agent architecture advisor,
                         ETL, agentic-AI security review, MCP tool auditing,
                         agent-builder (drafts new agents/skills), frontend
                         design/content/QA/accessibility/performance,
                         commit/PR/docs, rubber-duck, developer, e2e-tester,
                         verifier, researcher, pr-babysitter, token-optimizer,
                         learning-fixer)
.claude/skills/         40 reusable skills — general engineering
                         practices, design patterns, database design,
                         auth and sessions, UI design/states/forms/writing,
                         frontend state and data, API/interface design, spec-driven
                         development, deprecation/migration, observability,
                         AI/agent system architecture (workflow patterns,
                         memory types, gateway/caching/resilience/scaling
                         around a core AI service), meta-skills for the
                         agentic system itself (multi-agent-review,
                         adversarial-design-debate, self-learning,
                         setup-agent-system, create-agent-or-skill), frontend
                         hydration safety + testing + accessibility/
                         performance, PDF/Excel/CSV/ETL data-processing
                         patterns, and agentic-AI-specific security (OWASP LLM
                         Top 10, lethal trifecta, MCP supply chain, agent
                         observability)
.claude/rules/          13 rules Claude Code applies automatically, some
                         path-scoped (component conventions, anti-bloat, CI
                         workflow, design principles, prior art and licensing,
                         agent authority, dependency trust, brief template,
                         brief paths, usage counts, gate self-match, session
                         conclusion, change evidence)
CLAUDE.md               the index: overview, every agent and skill, working conventions
```

## Agents that run code
`developer`, `verifier`, `e2e-tester` and `pr-babysitter` run shell commands. Run them only in a sandbox with
limited network, with the permissions template `docs/proposed/settings.json` (shipped by the agent-safety
change) installed first. The limits written in their files are instructions, not enforcement.

- Limited network means no outbound access except localhost and the named test target, and no package
  registry; these agents must not install anything. Exception: `pr-babysitter` may also reach the code host's
  API (and nothing else) because it reads PR and CI state.
- `developer`, `verifier` and `e2e-tester` also need no credentials in the environment. `verifier` executes
  code from the diff, so never run it on a machine holding personal or production credentials.
- `pr-babysitter` needs a read-only token instead: a fine-grained token scoped to the single repo being
  watched, with read access to pull requests, actions and contents only. Never a write-enabled login or a
  personal full-scope login. It never posts, edits, comments or creates anything.
- Transcript retention: keep the session transcript of every run, so each tool call can be reconstructed
  afterwards.

## Change evidence for risky code
Agent reports say what an agent claims. For code a project marks as high risk (auth, audit, billing,
regulated data), `.claude/rules/change-evidence.md` adds evidence CI checks itself: one short record per
change, a tests-only red commit before the implementation, and a CI job that reruns the gate at the red
commit (must fail) and at the head (must pass). Install it from `docs/proposed/` (`check_evidence.py`,
`evidence-check.yml`, `high-risk-paths.example`). Every PR from the flow also carries a metrics line, so the
workflow's cost and catch rate can be measured.

## Getting started
1. Start with the `planner` agent — describe what you're trying to do and
   it will route you to the right agent(s) and present plan options before
   any implementation begins.
2. Read `CLAUDE.md` for the full agent/skill map.
3. If you're adapting this into a specific project, add your own
   project-specific data/config in the consuming repo — keep it out of
   these generic agent/skill definitions so this platform stays reusable.

## Using it
Everything is plain, readable files; no plugin install is involved. Copy what you need into a project:

```bash
cp -r .claude/agents .claude/skills .claude/rules your-project/.claude/
```

Or into `~/.claude/` for personal use, though installing all 43 agents at user level makes each of them a
candidate for automatic delegation in every project. Per project, or a hand-picked subset, is the safer default.
Do not copy this repo's `CLAUDE.md` over your own: it describes this repo. Merge the parts you want.

To check it took, run `claude -p "ok" --agent no-such-agent` in the project; Claude Code answers with the
list of agents it can see.

This repo targets Claude Code only. It no longer ships a GitHub Copilot layout.

## Extending this system

New agents/skills/instructions should go through `agent-builder` (backed by the
`create-agent-or-skill` skill), which does a mandatory web-research pass before
drafting — checking official docs and comparable published agent-system designs
for current best practice, rather than drafting purely from static knowledge.
`agent-builder` returns a draft; a human reviews it before it is written.
Drift and recurring gaps are handled via the `self-learning` skill, which proposes
a fix to the agent, skill, or instruction that missed them, applied after human
approval.

## Securing the agentic system itself
Beyond securing the code an agent works on, this platform includes skills
and agents that secure the **agents themselves** — grounded in the OWASP
Top 10 for LLM Applications (2025), OWASP's Agentic AI – Threats and
Mitigations paper, and Simon Willison's "lethal trifecta" concept:
`agentic-ai-security`, `mcp-server-hardening`, and `observability-for-agents`
skills, reviewed by the `agentic-ai-security-reviewer` and `mcp-tool-auditor`
agents.

### Securing the machine
Permission patterns in settings are a speed bump, not a boundary. The real controls are:

- a sandbox with limited network and filesystem access
- no credentials on the host
- server-side branch protection on `main`

`docs/proposed/settings.json` is a partial template (`permissions.deny` and `permissions.ask` only, no hooks).
A human installs it by hand; no agent does. From the root of the project you are protecting, with `SRC` set
to your copy of this repo:

```bash
mkdir -p .claude
cp -n "$SRC/docs/proposed/settings.json" .claude/settings.json
```

`cp -n` leaves an existing `.claude/settings.json` alone; in that case merge the `permissions.deny` and
`permissions.ask` entries yourself.

Patterns cannot stop these:

- a file that is written and then run
- `npm test`, `npm run`, `make` and other task runners, which run whatever the project defines
- `cdk synth` and `terraform plan`, which execute project code and providers
- recursive readers (`grep -r`, `tar`), which read a secrets file without naming it
- any binary not on the lists, such as `docker`
- `ask` rules match the start of a command, so `gh -R o/r issue create` does not prompt

Treat the deny patterns as a seatbelt, not a sandbox.

## Related project
[`ai-security-pipeline`](https://github.com/kg-ng/ai-security-pipeline) —
a standalone Node/TypeScript security-scanning CLI/GitHub Action
(dependency audit, secret scan, native code-pattern scan, LLM-assisted
triage) that pairs naturally with the `security-remediator` and
`devsecops-pipeline` agents here.

## License
MIT
