---
name: design-patterns
description: Lookup table from a concrete design problem to a pattern, with when NOT to use it. Use when a design feels tangled, when about to add an abstraction, or when reviewing code that has pattern names in it.
---

# Design Patterns

## Overview

A pattern is a named answer to a recurring problem. Start from the problem, not the pattern. The default is no pattern: plain functions and data. Add a pattern only when you can name the pain it removes (duplication in three places, a test you cannot write, a dependency you must swap).

## When to Use

- You feel the urge to add an interface, factory or base class
- A change keeps touching many files for one reason
- A review comment says "this needs a pattern"
- Choosing how to coordinate writes that cross a database or service boundary

## When NOT to Use

- One implementation, one caller, no test pain: write the function
- To look architectural. Indirection has a reading cost paid by every later reader
- For AI-agent workflow shapes (chains, routers, orchestrators, memory): see `ai-system-architecture`
- For SOLID principles: see `references/solid-principles.md`

## Process

1. Write the problem in one sentence, with the concrete pain.
2. Find the row below. If none fits, write the simplest code and wait.
3. Check the "when NOT" column against your case.
4. Introduce it in the smallest scope, with a test that would fail without it.

### Code-level patterns

| Problem | Pattern | When NOT to use |
|---|---|---|
| Business code is full of SQL or ORM calls and cannot be tested without a database | **Repository**: an interface of domain-level read and write methods hiding storage | The ORM already is your abstraction and tests run on a real test database; do not wrap it a second time |
| Several writes must succeed or fail together across repositories | **Unit of work**: one object tracks changes and commits once | Single-statement writes, or a framework that already scopes a transaction per request |
| Behaviour varies by rule (pricing, sorting, retry policy) and the `if` chain keeps growing | **Strategy**: pass the behaviour in as a function or object | Two branches that never change; a plain `if` is clearer |
| Your code depends on a third-party API shape you may change or fake | **Adapter**: a thin wrapper translating that API to your own interface | The vendor SDK is used in one place and you have no plan to swap it |
| The wire or database shape differs from what the domain needs, or you must not leak internal fields | **Data transfer object (DTO)** with explicit mapping | Internal calls inside one module where the types already match |
| Object creation needs many options or must hide which class is built | **Factory** function | A constructor with two arguments |
| Many callers need the same step before or after a call (logging, auth, retry) | **Decorator** or middleware | Only one caller needs it |
| One event must notify several unrelated parts | **Observer** or event emitter | A direct call to one known collaborator; events hide the call path |
| A feature needs a complex setup order hidden behind one call | **Facade**: a small entry function over several internals | It just forwards one call |
| Behaviour depends on a state with legal transitions (order: new, paid, shipped) | **State machine**: explicit states and an allowed-transition table | A boolean flag with two values |
| An object has many optional parts to assemble | **Builder** | Few fields; use named arguments or an options object |
| Global config or a shared client is needed | Pass it in (dependency injection) | Do not use a singleton for mutable state; it hides coupling and breaks tests |

### Data and distributed patterns

| Problem | Pattern | When NOT to use |
|---|---|---|
| Two requests may change the same row | **Optimistic lock** (version column) or **pessimistic lock** (`FOR UPDATE`) | Rows with a single writer |
| A client may retry a write | **Idempotency key** stored with the effect | Reads, and writes that are naturally repeatable (set, not increment) |
| A write must also publish an event, and either can fail | **Transactional outbox**: write the event into an outbox table in the same transaction, a relay publishes it | One database, no broker, no other consumer |
| A message may be delivered more than once | **Idempotent consumer**: record processed message ids with a unique constraint | Consumers whose effect is already a repeatable set |
| A business process spans several services, each with its own database | **Saga**: local transactions plus compensating actions | A single database can do it in one transaction; use that |
| A read path needs a different shape than the write path, and has proven load | **CQRS-style read model** | Ordinary CRUD where one table serves both |
| A downstream dependency is failing and callers pile up | **Circuit breaker** with timeout and fallback | Calls that already fail fast and cheaply |
| Calls fail transiently | **Retry with backoff and jitter**, capped, only for idempotent calls | Non-idempotent calls without a key; permanent errors such as 4xx |

Details for the database rows are in `database-design`. A skill named `distributed-systems-patterns` is not present in this repository; until it exists, keep distributed work to the rows above and escalate larger designs to a design review.

### Patterns for AI-enabled systems (pointers only)

- Workflow versus agent, routing, evaluator loops and memory: `ai-system-architecture`
- Untrusted model output, tool limits, injection: `agentic-ai-security` and `security-and-hardening`
- Trace and cost visibility: `observability-for-agents`
- A cross-check by a second agent: `multi-agent-review`

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "We might swap the database someday" | You rarely do; pay the abstraction when the swap is planned. |
| "Patterns make it professional" | Readers pay for every layer. Simple code is the professional result. |
| "Everything should have an interface" | An interface with one implementation is noise until a second appears. |
| "A singleton is easier than passing it in" | It is easier until the first test needs a different one. |

## Red Flags

- A class or file named after the pattern (`Manager`, `Factory`, `Helper`) with one use
- More lines of structure than lines of behaviour
- A repository wrapping a repository
- Event emitters used where a direct function call would do
- Retry added around a non-idempotent call

## Verification

- [ ] The pain the pattern removes is written in the change description
- [ ] The "when NOT" column was checked against this case
- [ ] A test fails without the pattern, or the duplication is visible in the diff
- [ ] A new reader can follow the call path in one sitting

## References

- Refactoring Guru pattern catalogue: https://refactoring.guru/design-patterns
- Transactional outbox: https://microservices.io/patterns/data/transactional-outbox.html
- Saga: https://microservices.io/patterns/data/saga.html
