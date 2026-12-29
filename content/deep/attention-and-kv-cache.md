title: Attention and the KV cache
lessons: 01
summary: Attention worked out by hand, why keys and values can be reused, and what the cache costs.

## Attention by hand

Take one query, three earlier tokens and a dimension of 2:

```text
q  = [1, 0]
k1 = [1, 0]   k2 = [0, 1]   k3 = [1, 1]

dot products     q·k      = 1, 0, 1
scale by √2               = 0.707, 0, 0.707
softmax                   = 0.401, 0.198, 0.401
output = 0.401·v1 + 0.198·v2 + 0.401·v3
```

The query matches k1 and k3 equally, so the output is mostly a blend of v1 and v3. Token 2 still contributes, because softmax never gives exactly zero.

## Why scale by √d

If the entries of q and k are independent with variance 1, their dot product has variance d. At d = 128 the typical score is about ±11. Softmax over scores that far apart puts nearly all the weight on one token, and its gradient almost vanishes. Dividing by √d brings the variance back to 1.

## Why the cache is valid

The causal mask means that token 5 never sees token 6. Adding a new token therefore cannot change the keys and values of earlier ones, at any layer. They can be stored and reused exactly.

{{lab:kv_cache}}

The outputs are identical. Without the cache, the number of projections grows with the square of the length. With it, growth is linear.

The same fact explains **prefix caching**: two prompts that begin with the same tokens share the same keys and values up to the first difference. One changed token early in the prompt invalidates everything after it.

## What the cache costs

For a model with 32 layers, a head dimension of 128 and 16-bit values:

| Variant | KV heads | Cache per token | At 8,192 tokens |
|---|---|---|---|
| Multi-head | 32 | 512 KiB | 4 GiB |
| Grouped-query | 8 | 128 KiB | 1 GiB |
| Multi-query | 1 | 16 KiB | 128 MiB |

Grouped-query attention holds four times as many requests in the same memory as multi-head attention. That is why it became common.

## What the cache does not remove

Each decode step still reads every cached key and value, so attention work per token grows with context length. Long contexts slow decode gradually. They also cost memory for the whole life of the request, including while it waits on a slow client.

## Check yourself

- Why can an encoder that attends in both directions not use this cache while text is being added?
- A timestamp sits at the start of a 6,000-token system prompt. How much of the prompt can be reused between requests?

The answers: every new token would change the earlier representations, and almost none, because everything after the timestamp differs.
