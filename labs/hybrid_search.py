"""Hybrid retrieval in miniature: BM25 + vector ranking, fused with RRF, then measured.

The "embedding" is a character-trigram vector so the lab needs no model.
Swap embed() for a real embedding model and nothing else changes.
"""
import math
import re
from collections import Counter

DOCS = {
    "d1": "Refunds are issued to the original payment method within five days",
    "d2": "Error E4012 means the access token expired; sign in again",
    "d3": "Reset your password from the account security page",
    "d4": "Cancelled orders are reimbursed automatically",
    "d5": "Error E4013 means the request was rate limited; retry later",
}
# query -> ids a human judged relevant
GOLDEN = {
    "E4012": {"d2"},
    "how do refunds work": {"d1"},
    "resetting passwords": {"d3"},
    "reimbursement for a cancelled order": {"d4"},
}


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25(query, k1=1.2, b=0.75):
    toks = {d: words(t) for d, t in DOCS.items()}
    avg = sum(map(len, toks.values())) / len(toks)
    scores = {}
    for d, ts in toks.items():
        tf, s = Counter(ts), 0.0
        for q in words(query):
            df = sum(q in t for t in toks.values())
            idf = math.log(1 + (len(toks) - df + 0.5) / (df + 0.5))
            s += idf * tf[q] * (k1 + 1) / (tf[q] + k1 * (1 - b + b * len(ts) / avg))
        if s > 0:
            scores[d] = s
    return sorted(scores, key=scores.get, reverse=True)


def embed(text):
    s = f" {' '.join(words(text))} "
    v = Counter(s[i:i + 3] for i in range(len(s) - 2))
    norm = math.sqrt(sum(x * x for x in v.values()))
    return {k: x / norm for k, x in v.items()}


def vector(query):
    q = embed(query)
    scores = {d: sum(q.get(k, 0) * x for k, x in embed(t).items()) for d, t in DOCS.items()}
    return sorted(scores, key=scores.get, reverse=True)


def rrf(*rankings, k=60):
    """Fuse by rank, so incomparable BM25 and cosine scores never get added."""
    scores = Counter()
    for ranking in rankings:
        for rank, d in enumerate(ranking, start=1):
            scores[d] += 1 / (k + rank)
    return [d for d, _ in scores.most_common()]


def evaluate(search, k=1):
    recall = mrr = 0.0
    for q, relevant in GOLDEN.items():
        ranked = search(q)
        recall += len(set(ranked[:k]) & relevant) / len(relevant)
        mrr += next((1 / i for i, d in enumerate(ranked, 1) if d in relevant), 0)
    return recall / len(GOLDEN), mrr / len(GOLDEN)


if __name__ == "__main__":
    for name, fn in [("bm25", bm25), ("vector", vector),
                     ("hybrid", lambda q: rrf(bm25(q), vector(q)))]:
        r, m = evaluate(fn)
        print(f"{name:7} recall@1={r:.2f}  MRR={m:.2f}")
