title: Observability for AI systems
group: Quality
summary: Traces, metrics and logs that explain a bad answer, a slow token or an unexpected bill.

## What to capture

A request that returns `200 OK` can still be wrong, slow or expensive. Observability must answer four questions: what happened, how good was it, how long did each part take, and what did it cost?

```text
trace: answer_question                      4.1 s
├─ authorise                                 12 ms
├─ retrieve            k=50 index=kb-v2     140 ms
├─ rerank              kept=8               180 ms
├─ chat model=…        in=6200 out=310      2.9 s   first token 620 ms
├─ execute_tool search_incidents            430 ms
└─ guardrail.output    verdict=pass          95 ms
```

Attach the versions of the prompt, model, index, tools and policy to every trace. Without them, "it got worse on Tuesday" cannot be explained.

## Standard names

OpenTelemetry defines [semantic conventions for generative AI](https://opentelemetry.io/docs/specs/semconv/gen-ai/), including `gen_ai.request.model`, `gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`. They still had *Development* status in late 2026, so names can change. Set them in one shared wrapper instead of throughout the code.

```python
from opentelemetry import trace

tracer = trace.get_tracer("assistant")

def traced_chat(client, model, messages, prompt_version):
    with tracer.start_as_current_span(f"chat {model}") as span:
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.model", model)
        span.set_attribute("app.prompt.version", prompt_version)
        reply = client.chat(model=model, messages=messages)   # your gateway client
        span.set_attribute("gen_ai.usage.input_tokens", reply.input_tokens)
        span.set_attribute("gen_ai.usage.output_tokens", reply.output_tokens)
        return reply
```

Propagate trace context across HTTP calls, queues and tool servers. For a queue, a span *link* often fits better than a parent, because processing may start much later.

## Metrics that matter

| Layer | Watch |
|---|---|
| Experience | Time to first token, time between tokens, end-to-end p50/p95/p99 |
| Quality | Task success, groundedness failures, escalation, abstention |
| Serving | Queue depth, running requests, KV-cache use, prefix-cache hit rate, preemptions |
| GPU | Memory, compute activity, power, temperature, hardware (XID) errors |
| Cost | Tokens and spend per tenant, feature and *successful* task |

`nvidia-smi` utilisation only means that some kernel was running. A GPU can show 100% while doing little useful work. Use DCGM profiling metrics and tokens per second to judge efficiency.

Averages hide the users who are suffering. Use histograms and percentiles, and never average percentiles from different machines: aggregate the histogram buckets instead.

```promql
histogram_quantile(0.95,
  sum by (le, model) (rate(vllm:time_to_first_token_seconds_bucket[5m])))
```

Keep label values bounded. User IDs, prompts and trace IDs belong in traces and logs. As Prometheus labels, they create millions of series.

## Privacy

Prompts and outputs often contain personal data. Record sizes, versions and verdicts by default. Capture content only by policy, with redaction, restricted access and short retention. Redact before export, since deleting data from a vendor's system later is hard.

## Sampling

Keep all errors, slow requests, safety events and negative feedback. Sample the ordinary rest. This is *tail-based* sampling: the decision waits until the trace is complete, so the collector must hold the spans in memory.

## Drift

Watch for change in **inputs** (new topics or languages), **retrieval** (falling scores, stale documents), **outputs** (length, refusals, judge scores) and **dependencies** (a provider updates a model). A fixed set of canary prompts run every hour separates "the model changed" from "the users changed".

Q: p95 latency doubled but p50 is unchanged. Where do you look?
A: At what the slow requests share: long prompts, one tenant, one replica, cache misses, a tool with retries. Compare slow traces with normal ones and find the span that grew. In serving, check queue time, KV-cache pressure and preemptions.

Q: Can you detect hallucinations in production?
A: Not directly, but you can measure signals. Check that citations exist, run a groundedness judge on a sample, and track corrections and escalations. State the judge's measured error rate next to the metric.

## Practice

Add tracing to the agent lab. Then break one tool, and find the cause using only the trace.
