title: Percentiles, histograms and tail latency
lessons: 10
summary: How percentiles are estimated, why they cannot be averaged, and how small delays multiply across steps.

## From buckets to a percentile

Prometheus histograms do not store every value. They count how many fell at or below each limit:

```text
at most 0.5 s     800
at most 1.0 s     940
at most 2.0 s     990
all             1,000
```

The 95th percentile is the 950th value. It lies between 1.0 s and 2.0 s, which holds 50 values, 10 of them needed:

```text
1.0 + (950 − 940) ÷ 50 × 1.0 = 1.2 s
```

This assumes that values are spread evenly inside the bucket. The true answer could be anything from 1 to 2 seconds. Put bucket limits near your targets. **Native histograms** choose fine buckets automatically and avoid most of this error.

## Why averaging percentiles fails

Server A handles 990 fast requests, with a p95 of 0.2 s. Server B handles 10 slow ones, with a p95 of 10 s. The average, 5.1 s, describes nobody. Fewer than 1% of requests are slow, so the real p95 is near 0.2 s. Add the bucket counts first, then compute the percentile.

## Tails multiply

If one call is slow 1% of the time, a request that needs several calls is slow more often:

| Calls that must all finish | Chance that at least one is slow |
|---|---|
| 1 | 1% |
| 10 | 10% |
| 50 | 39% |

An agent that takes 10 steps meets the p99 of its tools in one run out of ten. That is why p99 of a dependency matters even when your own target is p95.

## Reading a slow trace

1. Find the **critical path**: the chain of spans that determines the total. Shortening anything else changes nothing.
2. Look for **gaps** between spans. They are uninstrumented time: queueing, serialisation, a blocked event loop.
3. Compare with a normal trace of the same type, not with an average.
4. Check **repeated** spans. Three attempts may appear as one slow step.

For generated text, separate the parts:

```text
total ≈ queue + prefill + (output tokens − 1) × time per token
```

If the total grew but each term is steady, the answers got longer. That is a prompt change, not an infrastructure fault.

## Reducing the tail

- **Do less in sequence.** Run independent calls in parallel.
- **Set deadlines** on each step, based on the time that remains.
- **Hedge** cheap, read-only calls: send a second request once the first passes its p95, and use whichever returns first. Limit hedges to a few percent of traffic.
- **Isolate** long prompts from short ones, so they do not share a queue.

## Exemplars

An exemplar attaches a trace ID to a bucket. From a spike on a chart you can open a real request that caused it. This connects metrics, which show *that* something is wrong, to traces, which show *why*.

## Check yourself

p99 rose but p50 and p95 did not. The change affects under 5% of requests. Which grouping do you try first? Whatever could isolate a small group: tenant, prompt length, replica, tool or region.
