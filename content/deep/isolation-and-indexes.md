title: Transaction isolation and index design
lessons: 04
summary: Race conditions that survive a transaction, how each isolation level treats them, and how a B-tree answers a query.

## A transaction is not enough

Two requests each spend 80 from a balance of 100:

```text
T1: SELECT balance → 100
T2: SELECT balance → 100
T1: UPDATE balance = 20, COMMIT
T2: UPDATE balance = 20, COMMIT      spent 160, balance says 20
```

Both ran in transactions. At read committed, the default in PostgreSQL, this **lost update** is allowed. Four fixes:

```sql
-- 1. Let the database do the arithmetic, and check the condition
UPDATE account SET balance = balance - 80 WHERE id = 1 AND balance >= 80;

-- 2. Lock the row before deciding
SELECT balance FROM account WHERE id = 1 FOR UPDATE;

-- 3. Detect a change with a version column
UPDATE account SET balance = 20, version = 8 WHERE id = 1 AND version = 7;

-- 4. Use a stricter isolation level, and retry on failure
```

Prefer the first. It is one statement, and the row count tells you whether it worked.

## Write skew

Two doctors are on call, and the rule is that at least one must remain. Each checks that two are on call, then removes *themself*. They update different rows, so no row conflicts, and nobody is left.

| PostgreSQL level | Lost update | Write skew |
|---|---|---|
| Read committed | Possible | Possible |
| Repeatable read | Second writer gets an error | Possible |
| Serializable | Prevented | Prevented, with an error to retry |

At the stricter levels, the application must be ready to run the *whole* transaction again. Keep external calls outside it.

## How a B-tree answers a query

An index on `(tenant_id, created_at DESC)` is a sorted list:

```text
(41, 09:10) (41, 08:55) │ (42, 09:20) (42, 09:05) (42, 08:40) │ (43, 09:01) …
                          ▲ start here, read forwards, stop at the limit
```

A query for tenant 42 ordered by time jumps to one place and reads neighbours. No sort is needed. With `(created_at, tenant_id)`, tenant 42 is scattered across the whole time range.

The rule follows: **equality columns first, then the sort or range column**. After the first range condition, later columns can only filter entries, not narrow the search.

## Why the planner ignores an index

- The query returns a large share of the table, so a sequential scan is cheaper.
- The column is wrapped in a function. Index the expression instead.
- Statistics are stale or columns are correlated. Run `ANALYZE`, or create extended statistics.
- The types differ, which forces a cast.

**Covering** indexes add columns with `INCLUDE`, so the table itself may not be read. **Partial** indexes cover only some rows, such as `WHERE status = 'pending'`, and stay small. Every index slows writes, so remove those that are never used.

## Long transactions

PostgreSQL keeps old row versions while any transaction might need them. One forgotten session can stop cleanup across the database, and tables bloat. Set a limit on idle transactions, and never wait for an LLM response while holding one open.

## Check yourself

Which index serves `WHERE tenant_id = 42 AND rating = -1 ORDER BY created_at DESC LIMIT 20`? `(tenant_id, rating, created_at DESC)`: two equality columns, then the sort.
