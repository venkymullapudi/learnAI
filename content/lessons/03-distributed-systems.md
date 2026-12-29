title: Distributed systems and durable workflows
group: Foundations
summary: Idempotency, retries, Kafka, back-pressure and workflow engines: keeping long-running AI work correct when parts of it fail.

## Start from failure

A remote call has three outcomes: success, failure and *unknown*. A timeout tells you nothing about whether the work happened. Most reliability patterns exist to make the unknown case safe.

| Pattern | Problem it solves | Common mistake |
|---|---|---|
| Idempotency key | A retry repeats a side effect | Recording the key separately from the effect |
| Backoff with jitter | Clients retry in step | Retrying permanent errors |
| Deadline propagation | Work continues after the caller has left | A fresh full timeout at every hop |
| Circuit breaker | A slow dependency exhausts callers | One breaker for unrelated endpoints |
| Bulkhead | One tenant uses every worker | A single shared pool |
| Load shedding | Queues grow until everything times out | Unbounded queues |

Retry at one layer. If three layers each make three attempts, one request becomes 27 calls.

## Messaging and delivery semantics

In Kafka, a topic is split into **partitions**. Order is guaranteed only within a partition, and each partition is read by one consumer in a group. This has direct consequences:

- The partition key decides both ordering and load balance. Keying by customer keeps each customer's events in order, but one very busy customer creates a hot partition.
- Consumers beyond the partition count sit idle.
- Commit the offset *after* processing for at-least-once delivery. Committing before gives at-most-once.
- Kafka transactions provide exactly-once processing within Kafka. An external API call or database write still needs to be idempotent.

RabbitMQ is a broker with routing, per-message acknowledgement and priorities. It suits task queues. Kafka is a retained log. It suits replay, high volume and several independent readers.

{{lab:idempotent_consumer}}

The duplicate `m1` changes nothing because the dedupe record and the balance update commit together. `m3` can never succeed, so it goes straight to the dead-letter queue. A dead-letter queue is only useful with an owner, an alert and a replay tool.

## The outbox pattern

Writing to a database and then publishing an event can fail between the two steps. Instead, write the event to an `outbox` table in the same transaction. A relay publishes it later. The relay may publish twice, so consumers must be idempotent.

## Consistency trade-offs

During a network partition, a system must either refuse some requests or serve data that may be stale. Without a partition, there is still a trade-off between latency and consistency. Choose per operation: a payment needs a strong guarantee, while a "last viewed" list does not.

**Caching** adds another copy to keep right. Cache-aside with a time-to-live is a good default. Protect against stampedes by letting one request refresh a key while others wait or get the old value.

## Durable workflows

An agent run or data job may last hours, call many services and wait for a person. A workflow engine such as Temporal records each completed step in a history. After a crash, another worker replays that history and continues.

- **Workflow code must be deterministic**, because it is replayed. Time, randomness and network calls belong in activities.
- **Activities can run more than once**, so they must be idempotent.
- **Signals** deliver outside events such as an approval.
- **Long activities send heartbeats** so that a dead worker is detected.
- **Sagas** undo completed steps with compensating actions when a later step fails.

Graph frameworks with checkpointing, such as LangGraph, save agent state between nodes. That covers conversation state well. Use a workflow engine when you also need timers, retries and guarantees across many services.

Q: How would you process each event exactly once?
A: State the scope first. Delivery over an unreliable network is at-least-once if you want no loss. I would make the *effect* happen once: a unique event ID, recorded in the same transaction as the state change, with the offset committed afterwards.

Q: Consumer lag is growing. What do you do?
A: Check whether input grew or processing slowed. Look at lag per partition: one bad partition suggests a hot key or a poison message, and even lag suggests too little capacity. Then add consumers up to the partition count, batch downstream writes, or fix the slow dependency. Compare lag in time, not only in messages, with the freshness target.

Q: When is a workflow engine too much?
A: When the job is short, has one side effect and can restart from the beginning. A queue with an idempotent worker is simpler to run.

## Practice

Extend the lab so the process crashes after the database commit but before the offset commit. Show that restarting gives the same balance.
