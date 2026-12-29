title: Inference engineering
group: Serving
summary: Serving engines, continuous batching, KV cache, quantisation, speculative decoding, parallelism and MoE.

## What a serving engine does

An engine accepts requests, schedules them onto GPUs, manages KV-cache memory, runs optimised kernels and streams tokens.

| Engine | Consider it for |
|---|---|
| vLLM | Broad model and hardware support, active community, a sound default |
| SGLang | Heavy prefix reuse, structured output, large MoE deployments |
| TensorRT-LLM | Highest tuning effort on NVIDIA hardware |
| Triton Inference Server | Many model types behind one server |
| llama.cpp | CPU, laptop and edge devices |
| ONNX Runtime | Portable smaller models, embeddings, classifiers |

Ray Serve and KServe sit one level up: they deploy, route and scale engines. NVIDIA Dynamo coordinates distributed engines, including disaggregated serving and cache-aware routing. Benchmark with your own traffic, because rankings change with model, hardware and version.

## Continuous batching

Static batching waits for the longest sequence before starting new work. Continuous batching admits a new request as soon as one finishes.

{{lab:batching_sim}}

With widely varying output lengths, continuous batching does the same work in about a third of the time in this simulation. A long prefill can still stall everyone's decode, so engines use **chunked prefill** to mix pieces of a long prompt with ongoing decode steps.

## Managing the KV cache

Size per token is `2 × layers × KV heads × head dimension × bytes`. **Paged** allocation stores the cache in small blocks, so memory is not reserved for the maximum length.

**Prefix caching** reuses blocks when prompts begin identically. To benefit:

- put stable content first (system prompt, tools, documents) and variable content last
- keep timestamps and request IDs out of the prefix
- route requests with the same prefix to the same replica

When blocks run out, the engine **preempts** a request and later recomputes or restores it. Frequent preemption shows up as latency spikes. Lower concurrency, shorten the maximum length or add memory.

## Quantisation

| Format | Notes |
|---|---|
| FP8 | Good default on GPUs with native support, usually a small quality change |
| INT8 | Widely supported. Activations may need calibration |
| AWQ, GPTQ (4-bit weights) | Large memory saving. Test quality on your tasks |
| KV-cache quantisation | More concurrency. Test long contexts in particular |

Smaller weights reduce the bytes read for each decode step, which is why quantisation often improves speed as well as capacity. Evaluate on your own tasks: general benchmarks can hide losses in code, arithmetic or less common languages.

## Speculative decoding

A cheap draft proposes several tokens. The target model checks them in one pass and accepts the matching prefix. With the standard acceptance rule, the output distribution is unchanged. It helps most when text is predictable and load is low. At high load, rejected drafts waste compute that batching would have used.

## Splitting a model across GPUs

| Method | Splits | Use when |
|---|---|---|
| Tensor parallel | Each layer's matrices | The model does not fit one GPU, within a fast interconnect |
| Pipeline parallel | Groups of layers | The model must span nodes |
| Data parallel | Whole replicas | It fits, and you need throughput |
| Expert parallel | MoE experts | Large MoE models |

Use the fewest GPUs that hold the model and enough cache. Then add replicas. Tensor parallelism synchronises every layer, so scaling it across slow links is costly.

### Large MoE models

Experts are spread across GPUs, and tokens travel to the experts they need, which makes the network part of the model. A common design combines expert parallelism with **data-parallel attention**: each rank keeps its own requests and KV cache, and only expert work is exchanged. Popular experts create hot spots, so engines can replicate and rebalance them. All ranks step together, so one idle or slow rank holds back the rest.

### Disaggregated prefill and decode

Separate pools let each phase use suitable settings and stop long prompts from disturbing decode. The KV cache must then move between machines over a fast network, which adds latency and another way to fail. It is worth testing when prompts are long, load is high and both latency targets are strict. At small scale, chunked prefill on ordinary replicas is simpler and often as good.

## A vLLM starting point

```bash
vllm serve "$MODEL_PATH" \
  --served-model-name assistant-v3 \
  --tensor-parallel-size 2 \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90 \
  --max-num-seqs 128 \
  --enable-prefix-caching
```

Raise `--max-num-seqs` until time between tokens approaches its limit. Set `--max-model-len` from real traffic and not the model's maximum. Pin the engine version, and rerun benchmarks after each upgrade.

## Benchmark honestly

Report TTFT, time between tokens, throughput and **goodput**: the request rate that meets every latency target. Use the real distribution of prompt and output lengths and realistic prefix sharing. Send requests at a fixed *arrival rate*. A closed loop, which waits for a reply before sending more, hides queueing.

Q: Time to first token is high, but time between tokens is fine. What do you try?
A: Split TTFT into queue time and prefill time. For queueing, add replicas or limit admission. For prefill, shorten prompts, improve the prefix-cache hit rate and route by prefix. If long prompts are blocking short ones, enable chunked prefill or separate them.

Q: When is quantisation the wrong choice?
A: When evaluation shows a loss on a task that matters, when the hardware lacks fast kernels for the format, or when memory is not the constraint. It should be judged against a target, not applied by default.

Q: How do you upgrade a model in production?
A: Treat model, tokenizer, chat template, engine version and flags as one immutable release. Run quality and performance gates, warm the replicas, shadow, then canary with automatic rollback. Keep the old replicas until the new release has survived peak load.

## Practice

Serve a small model. Plot latency against request rate, and find the point where goodput falls. Then share a long system prompt across requests and repeat.
