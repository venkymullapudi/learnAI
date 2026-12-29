title: How vector indexes work
lessons: 05
summary: Graph search step by step, the recall and speed trade-off, quantisation, and why filters make it harder.

## The problem

Comparing a query with 10 million vectors of 768 dimensions takes 7.7 billion multiplications. An approximate index checks a small fraction and accepts that it may miss some neighbours. **Recall** measures how many of the true nearest results it finds.

## Searching a graph

Connect each vector to its near neighbours. To search, start anywhere, look at the neighbours, move to the closest and repeat. Keep a list of the best `ef` results seen, and stop when the next candidate is worse than all of them.

{{lab:graph_search}}

A larger `ef` finds more and compares more. The data here is small and random, so compare the *trend*, not the numbers, with a real index.

**HNSW** adds layers. The top layer holds a few points with long links, for crossing the space quickly. Each lower layer is denser. The bottom layer holds everything.

| Parameter | Effect | When you can change it |
|---|---|---|
| `m` | Links per point | Rebuild |
| `ef_construction` | Effort spent choosing links | Rebuild |
| `ef` or `num_candidates` | Effort per query | Any query |

Tune the query parameter first, since it needs no rebuild.

## The main alternative

**IVF** groups vectors into clusters and searches only the nearest few. It uses less memory and builds faster, but the clusters go stale as data changes, and neighbours just across a cluster border are missed unless you search more clusters.

## Quantisation

The graph walk needs only approximate distances, so it can use compressed vectors.

| Storage | Bytes for 768 dimensions | Relative |
|---|---|---|
| float32 | 3,072 | 1× |
| int8 | 768 | 4× smaller |
| binary | 96 | 32× smaller |

Retrieve more candidates than you need with the compressed form, then **rescore** them with the originals. Binary codes depend heavily on this step and work better in high dimensions.

## Filters

Suppose that only 1% of documents are visible to this user.

- **Filter after** the search: 100 candidates leave about one result.
- **Filter during** the search: the walk crosses excluded points but returns only allowed ones. A strict filter makes it wander much further.
- **Exact search** over the allowed set: best when that set is small.

Good engines switch between the last two automatically. Test latency with your *strictest* realistic filter, not without one.

## Deletes and updates

Most engines mark a vector as deleted and skip it. Work is wasted until segments are merged. In Elasticsearch each segment has its own graph, so many small segments mean many searches. Heavy updates therefore need merge capacity.

## Measuring recall

1. Sample a few hundred real queries.
2. Find the true neighbours by exact search.
3. Compare the index's results at several `ef` values.
4. Choose the smallest value that meets your target, with filters on.

This measures the *index*. Whether the neighbours are useful to a person depends on the embedding model, and needs judged queries.

## Check yourself

Recall@10 against exact search is 0.99, yet users say the results are poor. What is wrong? Not the index. The embedding model, the chunking or the lack of lexical search is the place to look.
