title: How LLMs work
group: Foundations
summary: Tokens, attention, prefill and decode, sampling and embeddings: the model knowledge every other lesson relies on.

## From text to next token

An LLM is a function that takes a sequence of tokens and returns a probability for every possible next token. Generation repeats that call, adding one token each time.

1. **Tokenise.** Text becomes integer IDs for subword pieces. English averages roughly four characters per token. Code and many non-Latin scripts use more tokens for the same amount of text, which raises cost and latency.
2. **Embed.** Each ID becomes a vector. Position is usually encoded by rotating the query and key vectors (RoPE).
3. **Transform.** Dozens of layers each apply attention, then a feed-forward network. Residual connections and normalisation keep training stable.
4. **Project.** The last vector becomes one score (logit) per vocabulary entry.
5. **Sample.** A rule picks the next token.

## Attention

Each token produces a query, a key and a value. A token's query is compared with the keys of all earlier tokens, and the resulting weights mix their values:

```text
Attention(Q, K, V) = softmax(Q Kᵀ / √d) V
```

Dividing by √d stops the dot products from growing with dimension and saturating the softmax. A causal mask hides later tokens.

Multi-head attention runs several of these in parallel. Because keys and values must be stored for every past token, modern models reduce how many they keep:

| Variant | Key/value heads | Effect |
|---|---|---|
| Multi-head (MHA) | One per query head | Largest cache |
| Grouped-query (GQA) | One per group of query heads | Much smaller cache, little quality loss |
| Multi-query (MQA) | One in total | Smallest cache, more quality risk |
| Latent (MLA) | Compressed representation | Small cache, more computation |

## Prefill and decode

Inference has two phases with opposite hardware profiles. Most serving decisions follow from this table.

| | Prefill | Decode |
|---|---|---|
| Work | Process the whole prompt in parallel | Generate one token per sequence per step |
| Usually limited by | Compute | Memory bandwidth |
| User sees | Time to first token (TTFT) | Time between tokens (TPOT or ITL) |
| Helped by | Prefix caching, shorter prompts | Batching, quantisation, speculative decoding |

The **KV cache** stores keys and values so decode does not recompute them. It turns a compute problem into a memory problem: it grows with every token of every active request.

## Dense and mixture-of-experts models

A dense model uses all its weights for every token. A mixture-of-experts (MoE) model routes each token to a few experts in each layer. It needs memory for all the experts but compute for only the active ones. That makes it cheap per token at high load, and awkward to place across GPUs.

## Sampling

- **Temperature** divides the logits. Lower values concentrate probability on the likeliest tokens.
- **Top-p** samples from the smallest set of tokens whose probabilities reach p. **Top-k** keeps the k likeliest.
- **Constrained decoding** masks tokens that would break a grammar or JSON schema. It guarantees the shape of the output, not that the values are true.

Temperature 0 does not guarantee identical output. Batch composition changes the order of floating-point operations, and MoE routing or a different kernel can tip a near-tie. Design for bounded variation: validate outputs, record inputs and versions, and keep decisions that must be exact in ordinary code.

## Embeddings and rerankers

An **embedding model** (bi-encoder) maps text to one vector, so similar meanings land close together. Documents are embedded once and searched quickly. A **reranker** (cross-encoder) reads the query and a document together. It is more accurate and far slower, so it only sees a short list.

Q: Why does output usually cost more than input per token?
A: Input tokens are processed in parallel during prefill, which uses the GPU's compute efficiently. Output tokens are produced one step at a time, and each step must read the weights and KV cache from memory. The hardware does less useful work per second.

Q: A long prompt makes the first token slow, but later tokens arrive at normal speed. Why?
A: Prefill time grows with prompt length and sets TTFT. After that, each decode step handles one new token. A longer cache adds some work per step, but far less than the prefill did.

Q: Does a larger context window remove the need for retrieval?
A: No. Long contexts cost more, respond more slowly, and models can miss details buried in them. Retrieval also provides access control, freshness and citations.

## Practice

Take a prompt you use often. Count its tokens in English, in code and in one other language. Work out how the cost changes at one million requests a day.
