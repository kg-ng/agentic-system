---
name: database-design
description: Designing relational schemas, safe migrations, indexes, transactions and concurrency. Use when adding or changing a table, writing a migration, debugging a slow query, or deciding how a write must behave under concurrent requests or retries.
---

# Database Design

## Overview

The database is the last line of defence for data correctness. Put the rules that must never break (uniqueness, references, not-null, valid ranges) in the schema, not only in application code. Application code has bugs, runs in many copies and gets bypassed by scripts; constraints do not.

## When to Use

- Adding a table, column or relationship
- Writing a migration against a live database
- A query is slow or a page does many queries
- Two requests can touch the same row, or a client may retry a write
- Choosing a transaction boundary or isolation level

## When NOT to Use

- Throwaway data that lives only in memory or a test fixture
- A key-value or document store used for what it is good at; apply the transaction and idempotency parts, skip the normalisation part
- Cross-service transactions: see `design-patterns`

## Process

### 1. Schema and keys
- Every table has a primary key. Use a surrogate key (bigint identity or UUID) unless a natural key is truly stable.
- Declare foreign keys. Choose `ON DELETE` on purpose: `RESTRICT` by default, `CASCADE` only for owned children.
- Add `NOT NULL`, `UNIQUE` and `CHECK` constraints for every rule you can state in one line.
- Store money as integer minor units or `numeric`, never float. Store timestamps in UTC as `timestamptz`.

### 2. Normalise first, denormalise with evidence
- Aim for third normal form: each fact stored once, each non-key column depends on the key.
- Denormalise only after a measured read problem. Record the copy's source of truth and how it is refreshed.

### 3. Migrations that roll forward safely
Deploys and migrations overlap: old code runs against the new schema for a while. Use expand, migrate, contract.

1. **Expand**: add the new column or table as nullable or with a default; old code keeps working.
2. **Migrate**: deploy code that writes both, backfill old rows in small batches.
3. **Contract**: after no code reads the old shape, add `NOT NULL`, then drop the old column in a later release.

- One concern per migration. Never edit a migration that has run anywhere shared.
- Avoid long table locks: create indexes concurrently where the engine supports it, and set a lock timeout.

### 4. Indexes and query plans
- Index foreign keys and every column used in frequent `WHERE`, `JOIN` and `ORDER BY`.
- A composite index serves queries that use its leading columns, so put the equality column first.
- Read the plan before and after: `EXPLAIN (ANALYZE, BUFFERS) SELECT ...` (PostgreSQL).

```sql
CREATE INDEX CONCURRENTLY orders_user_created_idx ON orders (user_id, created_at DESC);
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE user_id = $1 ORDER BY created_at DESC LIMIT 20;
```

- Red flags in a plan: sequential scan on a large table, estimated rows far from actual rows, a sort spilling to disk.
- Many queries per request usually means an N+1 pattern: fetch children in one query with a join or `WHERE id = ANY($1)`.

### 5. Row-level access
- Multi-tenant data carries a tenant id on every row, and every query filters on it.
- Prefer enforcing this in the database (PostgreSQL row-level security policies) so one forgotten `WHERE` cannot leak data.
- RLS caveat: table owners and roles with `BYPASSRLS` skip policies. The app connects as a non-owner role without `BYPASSRLS`, and the table sets `FORCE ROW LEVEL SECURITY`.

### 6. Transactions and ACID
- **Atomic**: all statements commit or none do. **Consistent**: constraints hold after commit. **Isolated**: concurrent transactions do not see each other's half-done work, to the degree the isolation level promises. **Durable**: committed data survives a crash.
- Wrap each business operation that changes more than one row in one transaction. Keep it short; never call a network service or wait for a user inside it.

| Isolation level | Prevents | Still allows | Use for |
|---|---|---|---|
| Read committed (common default) | dirty reads | non-repeatable reads, lost updates | simple reads and single-row writes |
| Repeatable read | the above plus non-repeatable reads | write skew (engine dependent) | reports needing a stable snapshot |
| Serializable | all anomalies | nothing, but transactions may abort | invariants across several rows |

Serializable aborts conflicting transactions, so the caller must retry the whole transaction:

```ts
async function withSerializableRetry<T>(fn: (tx: Tx) => Promise<T>, attempts = 4): Promise<T> {
  for (let i = 0; ; i++) {
    try { return await db.transaction(fn, { isolationLevel: 'serializable' }); }
    catch (e) { if (!isSerializationFailure(e) || i + 1 >= attempts) throw e; } // SQLSTATE 40001 or 40P01
  }
}
```

### 7. Locking
- **Pessimistic**: `SELECT ... FOR UPDATE` locks the row until commit. Use when conflicts are likely and the work inside is short. Lock rows in a consistent order to avoid deadlocks.
- **Optimistic**: add a `version` column and update with `WHERE id = $1 AND version = $2`; zero rows updated means someone else won, so reload and retry or report a conflict. Use when conflicts are rare.

### 8. Idempotency keys
A client may retry after a timeout, so a repeated request must not repeat its effect.

```sql
CREATE TABLE idempotency_keys (
  tenant_or_user_id text NOT NULL, key text NOT NULL, request_hash text NOT NULL,
  response jsonb, created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (tenant_or_user_id, key)
);
```

- Client sends a unique key per logical operation. Server inserts the key in the same transaction as the effect; a duplicate key returns the stored response.
- Scope keys per tenant or user, so one caller cannot collide with or read another's stored response. Reject a reused key whose request hash differs with 422. Expire stored responses (for example after 24 hours).
- Consumers of messages need the same protection: record processed message ids with a unique constraint.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The app validates it, no constraint needed" | A second code path or a script will skip the app check. |
| "Index everything to be safe" | Every index slows each write. Index what the plans show. |
| "Default isolation is fine" | Fine until two requests read, then write, the same invariant. |

## Red Flags

- Table with no primary key, or a foreign key column with no constraint
- `NOT NULL` added without default to a large live table
- Read-then-write on a balance or counter outside a transaction or lock
- A transaction that wraps an HTTP call
- Write endpoints with no idempotency protection

## Verification

- [ ] Constraints express each invariant in the schema
- [ ] Migration is expand, migrate, contract safe with old code running
- [ ] `EXPLAIN` checked for each new frequent query; indexes match it
- [ ] Concurrent-write cases tested (two parallel requests on one row)
- [ ] Retried write requests produce one effect

## References

- PostgreSQL transaction isolation: https://www.postgresql.org/docs/current/transaction-iso.html
- PostgreSQL explicit locking: https://www.postgresql.org/docs/current/explicit-locking.html
- PostgreSQL row security policies: https://www.postgresql.org/docs/current/ddl-rowsecurity.html
