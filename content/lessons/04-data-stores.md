title: SQL, NoSQL and data modelling
group: Foundations
summary: Schema design, indexes, query plans and choosing a store for high-volume writes and low-latency reads.

## Choose by access pattern

| Store | Strong at | Watch for |
|---|---|---|
| PostgreSQL, MySQL, Oracle | Transactions, joins, constraints | Scaling writes past one primary |
| Cassandra | High write volume, multi-region | Queries must match the partition key |
| MongoDB | Documents read and written whole | Unbounded arrays, duplicated data |
| Redis | Sub-millisecond reads, counters, locks | Memory cost, persistence settings |
| Snowflake and other warehouses | Scans over large history | Point lookups and frequent small writes |
| Elasticsearch | Text search and aggregations | Using it as the source of truth |

A relational database is a good default. Add another store when you can name the query that the first one cannot serve.

## Relational essentials

**Normalise first**, then duplicate data only for a measured read problem. Put rules in constraints: a unique index prevents duplicates even when two requests race, and an application check does not.

**Indexes** speed up reads and slow down writes. In a composite B-tree index, put equality columns first and the range or sort column after them.

```sql
CREATE TABLE feedback (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  tenant_id   BIGINT      NOT NULL,
  trace_id    TEXT        NOT NULL,
  rating      SMALLINT    NOT NULL CHECK (rating IN (-1, 1)),
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, trace_id)
);

-- Serves: one tenant's most recent feedback
CREATE INDEX feedback_recent ON feedback (tenant_id, created_at DESC);

EXPLAIN (ANALYZE, BUFFERS)
SELECT trace_id, rating
FROM feedback
WHERE tenant_id = 42 AND created_at > now() - interval '7 days'
ORDER BY created_at DESC
LIMIT 50;
```

Read a plan by comparing estimated rows with actual rows. A large gap means stale statistics or correlated columns, and leads to a poor join choice. Then look for sequential scans that return few rows, and sorts that spill to disk.

**Isolation levels** decide which anomalies are possible. PostgreSQL defaults to read committed, which allows a read-then-write race. Use `SELECT ... FOR UPDATE`, an atomic `UPDATE`, a version column, or serializable isolation with retries.

## Modelling for Cassandra

Start with the query and design one table for each. The partition key decides which nodes hold the row. The clustering key decides order inside the partition.

```sql
CREATE TABLE events_by_device (
  device_id  text,
  day        date,
  ts         timestamp,
  event_id   uuid,
  payload    text,
  PRIMARY KEY ((device_id, day), ts, event_id)
) WITH CLUSTERING ORDER BY (ts DESC, event_id ASC);
```

Adding `day` to the partition key stops a busy device's partition from growing forever. With replication factor 3, reading and writing at `QUORUM` means the two sets overlap, so a read sees the latest acknowledged write.

## Ingesting high volume

1. Accept events, validate the schema and append to a log such as Kafka.
2. Write in batches, using an upsert with a natural key so replays are safe.
3. Partition large tables by time. Dropping an old partition is far cheaper than deleting rows.
4. Keep raw events, so derived tables can be rebuilt after a bug.

Schema changes on a live system follow *expand, migrate, contract*: add the new column, write both, backfill in batches, switch reads, then remove the old column.

## Multi-tenancy

Put `tenant_id` in every key and index. Enforce it below the application where you can, for example with PostgreSQL row-level security. A forgotten `WHERE` clause should return nothing, not another customer's data.

Q: A query is fast in testing and slow in production. How do you investigate?
A: Run `EXPLAIN (ANALYZE, BUFFERS)` with production-like parameters. Compare estimates with actual rows, and check for data skew: one large tenant may need a different plan. Also check lock waits, cache hit rate and connection-pool saturation, because the query itself may not be the problem.

Q: How would you store chat history for millions of users?
A: The main query is "latest messages in one conversation". Partition by conversation and order by time. Cap or bucket very long conversations, set a retention period, and make deletion by user possible from the start, because privacy requests need it.

## Practice

Load a million rows into the feedback table. Compare the plan with and without the index. Then reverse the index columns and explain the change.
