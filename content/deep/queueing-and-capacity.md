title: Queueing and capacity
lessons: 14, 16
summary: Little's law, why latency explodes near full load, and what that means for replicas and autoscaling.

## Little's law

For any stable system:

```text
requests in the system  =  arrival rate × average time in the system
          L             =       λ       ×            W
```

If 20 requests arrive per second and each takes 6 seconds, 120 are in progress on average. If one replica holds 30 at your latency target, you need at least four, before any allowance for peaks. The law needs no assumptions about distribution, so it is a good first check on any capacity plan or dashboard.

## Load and waiting

Requests do not arrive evenly. Bursts create queues even when average capacity is sufficient.

{{lab:queueing}}

Two effects stand out:

- **Waiting grows like `1 / (1 − load)`.** Going from 70% to 95% load looks like better efficiency, but multiplies the wait many times.
- **Larger pools wait less** at the same load, because a free server is easier to find. One shared pool of eight beats eight separate queues.

Service times for LLMs vary more than in this simulation, since output length differs so widely, and that makes queues worse. On the other hand, a batching engine serves many requests at once and slows gradually. Use the shape as a guide, and take the numbers from a load test.

## Choosing target utilisation

| Workload | Typical target | Reason |
|---|---|---|
| Interactive, small pool | 50–65% | Little room to absorb bursts |
| Interactive, large pool | 65–80% | Pooling smooths the load |
| Batch | 90% or more | Nobody is waiting |

These are starting points. Fill spare interactive capacity with batch work that can be preempted.

## Losing a replica

Four replicas at 75% load are fine until one fails. The other three then need 100%, and the queue grows without limit. Plan for `N − 1`:

```text
load after failure = load × N ÷ (N − 1)
```

To stay at or below 80% after losing one of four, normal load must not exceed 60%.

## Why autoscaling is not enough

Suppose a new replica needs four minutes to start, and traffic doubles from 80% of capacity to 160%. The excess, 60% of capacity, accumulates for the whole four minutes. That backlog equals 2.4 minutes of full-capacity work, and it must be cleared *on top of* new traffic. Meanwhile users time out and retry.

What helps: scale on queue depth rather than utilisation, keep a warm reserve, scale ahead of known peaks, shed load early and send overflow elsewhere.

## Admission control

A bounded queue with a quick rejection beats an unbounded one. Work out the longest useful queue:

```text
max queue length = acceptable wait × service rate
```

If users accept a wait of 2 seconds and a replica completes 5 requests per second, allow 10 in the queue. Anything beyond that would time out anyway, after using GPU time.

## Check yourself

Average utilisation is 45%, but p95 waiting time is high. How? Averages hide bursts and imbalance. Check utilisation over seconds instead of minutes, and compare replicas: cache-aware routing may be sending most traffic to one.
