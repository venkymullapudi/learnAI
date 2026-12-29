"""One attention head, with and without a KV cache: same output, far less work."""
import math
import random

D = 8
rng = random.Random(0)
matrix = lambda: [[rng.gauss(0, 0.4) for _ in range(D)] for _ in range(D)]
WQ, WK, WV = matrix(), matrix(), matrix()
projections = 0


def project(w, x):
    global projections
    projections += 1
    return [sum(a * b for a, b in zip(row, x)) for row in w]


def attend(q, keys, values):
    scores = [sum(a * b for a, b in zip(q, k)) / math.sqrt(D) for k in keys]
    top = max(scores)
    weights = [math.exp(s - top) for s in scores]        # subtract max for stability
    total = sum(weights)
    return [sum(w * v[i] for w, v in zip(weights, values)) / total for i in range(D)]


def without_cache(tokens):
    out = []
    for t in range(1, len(tokens) + 1):                  # recompute the whole prefix
        keys = [project(WK, x) for x in tokens[:t]]
        values = [project(WV, x) for x in tokens[:t]]
        out.append(attend(project(WQ, tokens[t - 1]), keys, values))
    return out


def with_cache(tokens):
    keys, values, out = [], [], []
    for x in tokens:                                     # only the new token is projected
        keys.append(project(WK, x))
        values.append(project(WV, x))
        out.append(attend(project(WQ, x), keys, values))
    return out


if __name__ == "__main__":
    tokens = [[rng.gauss(0, 1) for _ in range(D)] for _ in range(64)]
    slow = without_cache(tokens)
    n_slow, projections = projections, 0
    fast = with_cache(tokens)
    print("identical outputs:", slow == fast)
    print(f"projections without cache: {n_slow}, with cache: {projections}")
