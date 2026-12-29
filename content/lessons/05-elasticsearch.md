title: Elasticsearch and vector search
group: Retrieval
summary: Mappings, analyzers, shards, lifecycle, query tuning, and hybrid lexical and vector search.

## Mappings and analyzers

An inverted index maps each term to the documents that contain it. The **analyzer** decides what a term is: a tokenizer splits the text, and filters lowercase, stem or add synonyms. A search misses when index-time and query-time analysis disagree.

- `text` is analysed, for full-text search.
- `keyword` is stored whole, for filters, sorting and aggregations.
- Use both on one field when you need both.
- Set `dynamic` to `strict` or `false` in production. Uncontrolled fields cause mapping explosion.

```json
PUT kb-v1
{
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 1,
    "analysis": {
      "filter": { "en_stem": { "type": "stemmer", "language": "english" } },
      "analyzer": {
        "kb_text": {
          "type": "custom", "tokenizer": "standard",
          "filter": ["lowercase", "en_stem"]
        }
      }
    }
  },
  "mappings": {
    "dynamic": "strict",
    "properties": {
      "tenant":    { "type": "keyword" },
      "acl":       { "type": "keyword" },
      "title":     { "type": "text", "analyzer": "kb_text",
                     "fields": { "raw": { "type": "keyword" } } },
      "body":      { "type": "text", "analyzer": "kb_text" },
      "updated":   { "type": "date" },
      "embedding": { "type": "dense_vector", "dims": 768,
                     "index": true, "similarity": "cosine" }
    }
  }
}
```

Most existing field mappings cannot be changed. Create `kb-v2`, reindex, and move an **alias** from the old index to the new one in a single atomic request. Applications only ever use the alias.

## Shards and replicas

A shard is a Lucene index. Primaries split the data, and replicas add availability and read capacity. The number of primaries is fixed at creation, apart from the split and shrink operations.

- Elastic's general guidance is 10–50 GB per shard.
- Too many small shards waste heap and slow the cluster state. This is the most common sizing error.
- A search visits one copy of each relevant shard, so its latency follows the slowest one.
- Custom routing by tenant avoids that fan-out, but a large tenant can overload one shard.

## Queries

Put yes/no conditions in `filter`: they skip scoring and can be cached. Put relevance in `must` or `should`. **BM25** scores a term higher when it is rare across the index and frequent in the document, with diminishing returns and a length correction.

Terms aggregations are approximate across shards. Raise `shard_size` for better accuracy, and use a composite aggregation to page through every bucket. For deep paging, use `search_after` with a point in time instead of a large `from`.

## Vector and hybrid search

Exact nearest-neighbour search compares every vector. **HNSW** walks a layered graph instead, which is fast and approximate.

| Setting | Raise it to | Cost |
|---|---|---|
| `m` | Improve recall through more links | Memory and indexing time |
| `ef_construction` | Build a better graph | Indexing time |
| `num_candidates` | Improve recall at query time | Latency |

Vectors dominate memory. One float32 vector of 768 dimensions takes about 3 KB. Quantisation stores smaller versions (int8, int4 or binary) for the graph walk, then rescores the best results with the originals. Defaults depend on version and dimensions, so set the index type explicitly.

Lexical search finds exact identifiers and rare words. Vector search finds paraphrases. Combine them with a retriever:

```json
GET kb/_search
{
  "retriever": {
    "rrf": {
      "retrievers": [
        { "standard": { "query": { "bool": {
            "must":   { "multi_match": { "query": "reset expired token",
                                         "fields": ["title^2", "body"] } },
            "filter": [ { "term": { "tenant": "t1" } },
                        { "terms": { "acl": ["group-a"] } } ] } } } },
        { "knn": { "field": "embedding", "query_vector": [0.12, -0.03, "…"],
                   "k": 50, "num_candidates": 200,
                   "filter": [ { "term": { "tenant": "t1" } },
                               { "terms": { "acl": ["group-a"] } } ] } }
      ],
      "rank_window_size": 50
    }
  },
  "size": 10
}
```

The tenant and access filters appear in **both** branches. Filtering after the vector search could return too few results, and forgetting it in one branch leaks data.

## Index lifecycle management

For time-based data, write to a data stream. An ILM policy rolls over at a size or age, then moves old indices through warm, cold and frozen tiers and finally deletes them. Roll over on primary shard size so shards stay even.

## Tuning checklist

1. For slow searches, use the `profile` API and the slow log. Look for leading wildcards, scripts and too many shards.
2. For slow indexing, use the bulk API, lengthen `refresh_interval`, and drop replicas during an initial load.
3. If memory is under pressure, keep heap at or below half of RAM and below the compressed-pointer limit (about 30 GB). The file system cache needs the rest, and HNSW needs its vectors in it.
4. For wrong results, use `_analyze` to see the tokens and `_explain` to see the score.

Q: Search for "E4012" returns the wrong article. Why, and what is the fix?
A: Embeddings capture meaning and often blur identifiers. Add a lexical branch, and check with `_analyze` that the tokenizer keeps the code whole. A `keyword` subfield with a boost for exact matches makes it reliable.

Q: How do you change an analyzer without downtime?
A: Create a new index with the new analyzer, dual-write or replay changes, reindex the old data, compare relevance on a judged query set, and switch the alias. Keep the old index until you are sure you will not roll back.

## Practice

Index a few hundred of your own notes. Judge 20 queries, then measure lexical, vector and hybrid search separately. The next lesson provides the metrics.
