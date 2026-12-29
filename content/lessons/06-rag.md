title: Retrieval-augmented generation
group: Retrieval
summary: Parsing, chunking, hybrid search, reranking and cited answers, plus how to find which stage failed.

## The pipeline

```text
OFFLINE  parse → clean → chunk → add metadata and permissions → embed → index
ONLINE   understand query → retrieve (lexical + vector) → fuse → rerank
         → assemble context → generate with citations → verify → answer or abstain
```

RAG gives a model current, private and citable knowledge. It does not make a model truthful. A wrong passage leads to a confident wrong answer.

## Preparing documents

**Parsing** limits everything after it. Tables turned into word soup and lost headings cannot be repaired by a better model. Inspect parsed output by hand for each document type.

**Chunking** balances precision and context. Start with sections of about 300–500 tokens that follow the document's structure, then measure.

- Prefix each chunk with its document title and heading path.
- Keep tables, code blocks and numbered procedures whole.
- Use *parent-child* retrieval: search small chunks, then pass the larger parent section to the model.
- Store source, version, effective date, language and access groups with each chunk.

**Updates** matter as much as the first load. Use stable chunk IDs, re-embed only what changed, and remove deleted documents promptly. Changing the embedding model means re-embedding everything: vectors from different models cannot be compared.

## Retrieval that holds up

1. Retrieve 50–100 candidates from both lexical and vector search.
2. Fuse them with reciprocal rank fusion, which uses ranks rather than incomparable scores.
3. Rerank with a cross-encoder and keep the best 5–10.

{{lab:hybrid_search}}

BM25 misses "reimbursement" because the document says "reimbursed", a different token. The data is tiny, so treat this as a demonstration of the method and not as evidence that vector search always wins.

**Query rewriting** helps with follow-ups. "What about for students?" needs the previous turn folded in. Split multi-part questions into separate searches.

## Generating a grounded answer

Give each passage an ID. Tell the model to answer only from the passages, cite an ID for each claim, and say when the passages do not contain the answer. Then check in code that every cited ID was actually supplied. Checking that the passage *supports* the claim needs an entailment model or an LLM judge.

Abstaining is a feature. Decide in advance what happens: ask a clarifying question, show the search results, or hand over to a person.

## Measure each stage

| Stage | Metric | Question it answers |
|---|---|---|
| Retrieval | Recall@k | Did we fetch the evidence at all? |
| Ranking | MRR, nDCG@k | Is the best evidence near the top? |
| Context | Context precision | How much of what we sent was useful? |
| Answer | Faithfulness | Is each claim supported by the passages? |
| Answer | Correctness | Does it match the reference answer? |
| Refusal | Abstention precision and recall | Does it decline when it should, and only then? |

Diagnose in order. If the right passage was not retrieved, no prompt will fix the answer. If it was retrieved and ignored, look at ranking, context size and the prompt.

## Beyond the basic pattern

- **Agentic RAG** lets the model search, read and search again. It suits multi-step questions and costs more time.
- **Graph-based retrieval** helps when answers depend on relationships between entities.
- **Structured data** is better queried than embedded. Generate a read-only, validated query instead of embedding table rows.
- **Policy-heavy content** needs effective dates, regions and precedence rules as metadata. Two versions of a policy will look almost identical to an embedding model.

Q: Users report hallucinations in a RAG system. Walk me through your response.
A: Collect failing traces and label each by stage: missing from the corpus, not retrieved, ranked too low, ignored by the model, or conflicting sources. Fix the largest group first. Add those cases to the golden set, so the fix is measured and cannot silently regress.

Q: How do you enforce document permissions?
A: Filter inside the search query, using groups taken from the user's verified identity. Never rely on the prompt to hide text the model has already seen. Include permissions in cache keys, and test with a user who should see nothing.

Q: When would you use a long context instead of RAG?
A: For one bounded set of documents that fits comfortably, is used repeatedly and has no per-user permissions. Prompt caching then makes it economical. Large, changing or access-controlled collections need retrieval.

## Practice

Write 30 questions about a document set you know, including five it cannot answer. Record recall@10 and faithfulness, change only the chunk size, and measure again.
