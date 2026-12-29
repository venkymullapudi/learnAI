"""Speculative decoding: the draft changes the speed, never the distribution."""
import random
from collections import Counter

TARGET = {"a": 0.6, "b": 0.3, "c": 0.1}
DRAFTS = {"close": {"a": 0.5, "b": 0.3, "c": 0.2}, "poor": {"a": 0.1, "b": 0.1, "c": 0.8}}


def sample(p, rng):
    return rng.choices(list(p), weights=p.values())[0]


def verify(token, draft, rng):
    """Accept with probability min(1, target/draft); otherwise sample the shortfall."""
    if rng.random() < min(1, TARGET[token] / draft[token]):
        return token, True
    residual = {t: max(0, TARGET[t] - draft[t]) for t in TARGET}
    return sample(residual, rng), False


def generate(draft, n, k, rng):
    out, passes = [], 0
    while len(out) < n:
        passes += 1                                      # one target pass checks k drafts
        for _ in range(k):
            token, accepted = verify(sample(draft, rng), draft, rng)
            out.append(token)
            if not accepted:
                break
        else:
            out.append(sample(TARGET, rng))              # bonus token when all are accepted
    return out, passes


if __name__ == "__main__":
    rng = random.Random(3)
    print("target            ", TARGET)
    for name, draft in DRAFTS.items():
        out, passes = generate(draft, 100_000, k=4, rng=rng)
        freq = {t: round(c / len(out), 2) for t, c in sorted(Counter(out).items())}
        accept = sum(min(TARGET[t], draft[t]) for t in TARGET)
        print(f"{name:5} draft output ", freq,
              f" acceptance={accept:.0%}  tokens per target pass={len(out) / passes:.2f}")
