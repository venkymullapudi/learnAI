title: Diagnosing retrieval quality
lessons: 06
summary: One failing question followed through every stage, with fusion worked by hand and ways to fix chunking and ranking.

## One question, five possible failures

> "Can a part-time employee carry over unused leave?"

The answer is in a policy: a general rule in section 4, and an exception for part-time staff in a table in section 9.

| Where it can fail | What you see in the trace | Fix |
|---|---|---|
| Parsing | The table became loose words | A parser that understands tables |
| Chunking | The row lost its column headers | Repeat headers in each chunk |
| Retrieval | Section 9 is not in the top 100 | Hybrid search, query rewriting |
| Ranking | It is at position 34 | Reranker, or keep more candidates |
| Generation | It was in the prompt, but only section 4 was used | Ask for exceptions, reduce noise |

Read the trace from the top, and stop at the first stage where the evidence disappears. Fixing a later stage cannot help.

## Fusion by hand

Reciprocal rank fusion scores each document as the sum of `1 / (60 + rank)`:

```text
             lexical rank   vector rank   score
document A        1             10        1/61 + 1/70 = 0.0307
document B        3              3        1/63 + 1/63 = 0.0317   ← first
document C        2          not found    1/62        = 0.0161
```

Agreement between methods beats one excellent rank. That is usually right, but it hurts exact identifiers, which only lexical search finds. For those, detect the pattern and boost or search directly.

## Chunks that stand alone

A reader given only the chunk should understand it. This one fails:

```text
It does not apply to them unless approved in advance.
```

Add the document title and heading path to the text *before embedding*. Some teams also have a model write one sentence of context per chunk. That costs one call per chunk at indexing time, and must be measured like any other change.

Choose size by experiment. Small chunks match precisely and lose context. Large ones dilute the embedding, because one vector must represent several topics. Parent-child retrieval avoids choosing.

## How a reranker differs

An embedding model compresses the document *before* it has seen the question. A cross-encoder reads both together, so it can notice that "unless" reverses the meaning. Its cost grows with every candidate, which is why it follows a cheap first stage.

Recall before the reranker sets the ceiling. If the evidence is in the top 100 for 85% of questions, no reranker can take the final answer above 85%.

## Conflicting and outdated sources

Two versions of a policy look nearly identical to an embedding model. Filter by effective date and status in the query. If sources truly conflict, the answer should say so and cite both.

## A repair loop

1. Collect 50 failures and label each with its first failing stage.
2. Fix the most common stage.
3. Measure that stage's own metric, then the final answer.
4. Add the cases to the golden set.

## Check yourself

Recall@50 is 0.92, but the final answers are right only 70% of the time. Where do you look? After retrieval: ranking within the context limit, then generation. Retrieval is responsible for at most 8 points of the 30.
