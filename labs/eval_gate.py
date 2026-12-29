"""A release gate for a non-deterministic system: calibrate the judge, then
compare candidate with baseline on the same cases using a paired bootstrap."""
import random


def cohen_kappa(a, b):
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    expected = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return (observed - expected) / (1 - expected)


def paired_bootstrap(base, cand, rounds=5000, seed=0):
    """95% interval for the mean per-case difference."""
    rng, diffs = random.Random(seed), [c - b for b, c in zip(base, cand)]
    means = sorted(sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(rounds))
    return means[int(rounds * 0.025)], means[int(rounds * 0.975)]


def gate(base, cand, safety_failures, max_drop=0.03):
    low, high = paired_bootstrap(base, cand)
    if safety_failures:
        return "BLOCK: safety cases must all pass", (low, high)
    if low < -max_drop:
        return "BLOCK: a regression beyond the limit is not ruled out", (low, high)
    return "PASS", (low, high)


if __name__ == "__main__":
    human = [1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0]
    judge = [1, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 1, 0]
    print(f"judge vs human kappa: {cohen_kappa(human, judge):.2f}")

    def scenario(fixed, broken, n=200):
        base = [1] * 160 + [0] * (n - 160)                  # baseline passes 80%
        cand = base[:]
        cand[:broken] = [0] * broken                        # newly failing cases
        cand[160:160 + fixed] = [1] * fixed                 # newly passing cases
        return base, cand

    for label, fixed, broken, safety in [("improvement", 14, 4, 0), ("noisy tie", 10, 10, 0),
                                         ("unsafe gain", 20, 2, 1)]:
        verdict, (lo, hi) = gate(*scenario(fixed, broken), safety_failures=safety)
        print(f"{label:12} diff 95% CI [{lo:+.3f}, {hi:+.3f}]  {verdict}")
