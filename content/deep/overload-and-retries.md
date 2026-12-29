title: Overload, retries and cascading failure
lessons: 16, 03
summary: How a brief slowdown becomes an outage that does not end, and the controls that prevent it.

## An outage in five steps

1. A provider slows down for 60 seconds.
2. Clients time out after 10 seconds and retry, up to three times.
3. Traffic is now up to four times normal, including requests whose clients have already gone.
4. The provider recovers its normal capacity, but the load is still several times that.
5. Requests keep timing out, so clients keep retrying.

The original cause has gone, and the outage continues. This is a **metastable failure**: the system has a healthy state and a broken state, and both sustain themselves. Recovery needs load to be *removed*, not just the first fault to be fixed.

## Why retries multiply

With three attempts at each of three layers, one user action can produce `3³ = 27` calls to the lowest layer. Controls, in order of value:

- **Retry at one layer**, normally the one closest to the failure that knows the operation is safe to repeat.
- **Retry budget**: allow retries up to, for example, 10% of normal requests. In a real outage the budget runs out at once, and load stays near normal.
- **Backoff with full jitter**: wait a random time between zero and an increasing limit. Without randomness, clients return in waves.
- **Respect `Retry-After`.**
- **Never retry** validation errors, refusals or exhausted quotas.

## Deadlines

Pass the *remaining* time with each call:

```text
user deadline      10.0 s
after retrieval     8.7 s left   → give the model 8.0 s
model takes too long             → stop. Do not start a second attempt that needs 6 s
```

A server should check the deadline before starting work. Processing requests whose callers have left is the main waste during overload.

## Circuit breakers

```text
closed ──too many failures──► open ──after a pause──► half-open
   ▲                            ▲                          │
   │                            └────── test fails ────────┤
   └──────────────── test succeeds ────────────────────────┘
```

While open, calls fail immediately and the fallback is used. Keep separate breakers per model and region, or one broken model will block the others. Count timeouts and overload as failures. Do not count a user's invalid request.

## Shedding load

When demand exceeds capacity, some requests will fail. The choice is *which*. Reject early, before doing any work, in a decided order: batch jobs, then anonymous users, then retries, and paying interactive users last. Serving 80% of requests well is better than serving all of them too late.

During overload, serving the newest request first can beat strict order, because the oldest callers have probably given up.

## Fallbacks can fail too

- The backup receives the full load at once and collapses. Test it at that load, or limit how much you send.
- It behaves differently. Prompts tuned for one model may break tool calls on another, so run the evaluation set on the fallback.
- It shares a dependency, such as the same region, gateway or credential.
- Nobody knows it is broken. Send it a little real traffic all the time.

## Recovering

Reduce load first: disable retries, shed traffic or block a caller. Let queues drain, or discard them if the work is stale. Then restore traffic in steps, watching the hit rate as caches refill. A cold cache makes the first minutes the most dangerous.

## Check yourself

A dependency failed for two minutes. Your service was down for forty. What do you look for? Retry volume, unbounded queues full of expired work and cold caches. Then add a retry budget and deadlines before you add capacity.
