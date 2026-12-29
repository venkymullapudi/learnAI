title: GPUs, CUDA and capacity planning
group: Serving
summary: Memory, bandwidth, profiling and interconnects, and turning a traffic forecast into a GPU count.

## The mental model

A GPU runs thousands of threads in groups that execute the same instruction. It is fast when work is parallel and data is already nearby.

```text
registers → shared memory (on chip) → L2 cache → HBM (device memory)
          → NVLink (other GPUs) → PCIe (host) → network (other nodes)
faster, smaller ─────────────────────────────→ slower, larger
```

Ask which resource limits a kernel. If it performs few operations per byte read, it is **memory-bound**, and more compute will not help. That is decode with small batches. If it performs many, it is **compute-bound**. That is prefill.

A useful upper bound for one sequence of a dense model is:

```text
decode tokens/s  ≤  memory bandwidth ÷ bytes of weights read per token
```

A model with 16 GB of weights on a GPU with 3.2 TB/s bandwidth cannot exceed about 200 tokens per second for one sequence. Batching shares that weight read across many sequences.

## CUDA fundamentals

- A **kernel** runs over a grid of blocks. Threads in one block share fast on-chip memory.
- **Streams** queue work asynchronously. The CPU continues until something forces a wait.
- Reading one value back, such as calling `.item()` in PyTorch, forces that wait. In a hot loop it is expensive.
- Host-to-device copies are slow. Use pinned memory and batch the transfers.
- Allocation is slow, so frameworks keep a memory pool. "Out of memory" can therefore mean fragmentation.

## Profile before changing anything

1. `nvidia-smi` and DCGM: is the GPU busy, hot, throttled or reporting errors?
2. Engine metrics: is time spent queueing, in prefill or in decode?
3. PyTorch Profiler: which operators dominate, and are there gaps between them?
4. Nsight Systems: a timeline of CPU, kernels, copies and communication.
5. Nsight Compute: one kernel in detail.

When you must time GPU work by hand, synchronise first. Otherwise you measure how quickly work was *queued*.

Gaps in the timeline mean the CPU, tokenizer or scheduler is the bottleneck. Check this before writing a kernel. Custom kernels, whether in CUDA, CUTLASS or the Triton language, are a last step for a proven hot spot. The Triton *language* and Triton *Inference Server* are unrelated projects.

## Interconnects

| Link | Role |
|---|---|
| NVLink, NVSwitch | GPU to GPU inside a node or rack |
| PCIe | GPU to host and network card |
| InfiniBand, RoCE | Node to node with RDMA |

**RDMA** lets a network card move data without involving the remote CPU. **NCCL** provides collective operations such as all-reduce and all-to-all. **NIXL** targets point-to-point transfers for inference, such as moving KV cache.

When multi-node inference is slow or hangs, check that NCCL chose the intended interface, that GPUs and network cards share a PCIe root, that every node runs the same versions, and, for RoCE, that congestion control is configured. Test the network alone before blaming the engine.

## Capacity planning

Start with memory, because it decides whether the model runs at all.

{{lab:gpu_sizing}}

The [sizing calculator](../calculator.html) runs the same formula in the browser. Then plan for throughput:

1. Forecast peak requests per second, and the distribution of input and output tokens.
2. Measure goodput for one replica at your latency targets.
3. `replicas = peak rate ÷ goodput per replica ÷ target utilisation`.
4. Add spare capacity for a failed node and for rollouts.

For example, a peak of 40 requests per second, 6 per replica and 70% target utilisation gives `40 ÷ 6 ÷ 0.7 = 9.5`, so 10 replicas, plus spares. Real token counts, not request counts, should drive the forecast.

**Scale up or spill over?** Loading a large model takes minutes, so autoscaling cannot absorb a sudden spike. Keep a warm buffer and send overflow to a cloud model through the gateway. Agree beforehand which data may leave, how quality differs and what it may cost. Owned GPUs become economical when utilisation stays high. Compare cost per million tokens *at your actual utilisation*.

Q: The GPU shows 100% utilisation, but throughput is poor. Why?
A: That number only says that a kernel was running. Small batches can keep it busy while waiting on memory. I would look at batch size, memory-bandwidth activity, tokens per second and gaps in the profile, then raise concurrency if the latency target allows.

Q: How many GPUs do you need for a 70B model?
A: In FP16 the weights take about 130 GiB, so two 80 GB cards barely hold them and leave little cache. Four give useful concurrency. In 4-bit, one card holds it with room for a modest number of sequences. The final count depends on context length, traffic and latency targets, so I would size by memory and confirm by load test.

## Practice

Use the calculator to compare FP16 and 4-bit for one model at 4K and 32K tokens per sequence. Explain which resource runs out first in each case.
