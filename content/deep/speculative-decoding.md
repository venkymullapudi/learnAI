title: Scheduling and speculative decoding
lessons: 13
summary: How an engine fills each step, what preemption costs, and why a draft model cannot change the output.

## One engine step

A continuous-batching engine repeats a short cycle:

```text
1. give one token of work to every running request (decode)
2. spend the remaining token budget on waiting prompts (chunked prefill)
3. allocate cache blocks; if none are free, preempt a request
4. run the model once for the whole mixed batch
5. sample, stream the tokens, release finished requests
```

The **token budget** per step sets the main trade-off. A large one finishes prompts sooner and improves time to first token. It also makes every step longer, which delays everyone's next token. A small one does the opposite.

For a 6,000-token prompt with 2,048 tokens of budget left per step, prefill takes three steps. Other users see three slightly longer gaps, instead of one long freeze.

## Preemption

When cache memory runs out, the engine evicts a request and usually recomputes it later, including the tokens already generated. The user sees a stream that stops and then continues. If this happens regularly, the engine has accepted more than it can hold. Admit fewer requests and let the rest wait *before* their first token.

## Speculative decoding

A single sequence is limited by memory bandwidth, as [explained in the GPU lesson](../lessons/14-gpu.html). Checking five tokens costs little more than producing one, because the weights are read once either way. So a cheap draft guesses, and the large model checks.

The rule for a draft token x is:

```text
accept with probability  min(1, target(x) / draft(x))
if rejected, sample from  max(0, target − draft), normalised, and stop
```

{{lab:speculative}}

Both drafts give exactly the target's distribution. Only the speed differs. Where the draft proposes a token too often, some copies are rejected. Where it proposes a token too rarely, the replacement step fills the shortfall. The two corrections cancel precisely.

### How much it helps

With acceptance rate a and k draft tokens, the expected output of one target pass is:

```text
(1 − a^(k+1)) ÷ (1 − a)        a = 0.9, k = 4  →  4.1 tokens
                               a = 0.3, k = 4  →  1.4 tokens
```

The speed-up is lower than this, because drafting takes time too. It also shrinks at high load: the GPU is then limited by compute, and rejected tokens are wasted work.

### Sources of drafts

| Source | Notes |
|---|---|
| Small model | Flexible, needs extra memory |
| Extra heads trained on the target | High acceptance, needs training |
| Copying from the prompt | Free. Excellent for editing and summarising |

## Structured output

Constrained decoding masks invalid tokens before sampling. When the grammar allows only one continuation, such as a fixed key name, the engine can emit it without running the model. The mask must be computed quickly, or it becomes the bottleneck at each step.

## What to watch

Running and waiting requests, cache use, preemptions, prefix-cache hit rate and draft acceptance rate. Together they explain most latency changes without a profiler.

## Check yourself

Speculative decoding improved your single-user test by 2×, but lowered throughput in production. Why? At production load the batch already fills the GPU. Disable it above a load threshold, or shorten the draft.
