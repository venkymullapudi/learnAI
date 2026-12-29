title: Distributed inference for large models
lessons: 13, 14
summary: How parallel layouts communicate, what MoE changes, and the arithmetic behind separating prefill from decode.

## What each layout sends

| Layout | Communication | Consequence |
|---|---|---|
| Tensor parallel | All-reduce, typically twice per layer | Needs NVLink-class latency |
| Pipeline parallel | Activations between stages | Tolerates slower links, adds latency |
| Data parallel (dense) | None between replicas | Scales easily |
| Expert parallel | All-to-all in each MoE layer | Network becomes part of every step |

A dense model with 80 layers under tensor parallelism synchronises about 160 times per generated token. If each takes 10 µs, that is 1.6 ms per token. At 100 µs over a slower network it is 16 ms, which is a large part of a typical latency target.

## How MoE routing works

For each token, a small router scores the experts and picks the top few, such as 8 of 256. Only those run. Their outputs are combined using the router's weights.

This separates two quantities that are tied together in dense models:

- **Memory** follows *total* parameters.
- **Compute per token** follows *active* parameters.

So a large MoE model needs many GPUs just to be loaded, and then needs a lot of traffic to keep them busy. At low traffic, the cost per token is poor.

### Wide expert parallelism

Spread the experts over many GPUs. Each GPU holds fewer experts, but receives tokens for them from *every* rank, so each expert gets a larger, more efficient batch. The price is an all-to-all exchange, out and back, in each MoE layer.

Attention is handled differently. With **data-parallel attention**, each rank keeps the full attention weights, its own requests and their caches. This works because attention weights are small in these models, and it avoids synchronising the cache.

### Uneven load

Some experts are popular, and which ones depends on the traffic: code and French may use different experts. The step finishes when the busiest GPU does. Engines count tokens per expert, copy the popular ones and move others. Rebalancing moves weights, so it is done occasionally.

All ranks take part in the exchange, so a rank with no requests must still run empty steps. Route new requests to keep ranks even.

## Separating prefill and decode

Mixed on one GPU, long prompts disturb decode. In separate pools, each can be tuned and scaled independently. The cache must then move:

```text
cache = 128 KiB per token × 8,192 tokens = 1 GiB

100 Gbit/s network   ≈  86 ms
400 Gbit/s network   ≈  21 ms
```

Models with larger caches need proportionally longer. Sending the cache layer by layer while prefill is still running hides much of this.

**Worth testing** when prompts are long, load is high, and both time to first token and time between tokens have strict targets.

**Probably not worth it** when prompts are short, prefix-cache hits are frequent, or you have only a few GPUs. Splitting a small pool causes one side to sit idle while the other queues, and the right ratio shifts with traffic through the day.

Compare it with chunked prefill on the *same number of GPUs*, using goodput. Include failures: what happens to a request when the decode node is lost after the transfer?

## Placement

Keep communication on the fastest link available: tensor-parallel groups inside one node, expert groups inside one high-speed domain, and prefill and decode pools on the same network fabric. Give the scheduler this topology, or it will place ranks wherever GPUs are free.

## Check yourself

A 70B model fits on 4 GPUs. You have 8. Do you use a tensor-parallel group of 8, or two groups of 4? Usually two groups of 4: more throughput, less synchronisation and one group survives a failure. Choose 8 if single-request speed matters most or the cache does not fit.
