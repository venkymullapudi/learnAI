"""Why latency explodes near full load. Poisson arrivals, exponential service, c servers."""
import heapq
import random


def simulate(load, servers, n=200_000, seed=1):
    """Service takes 1 s on average; load is the fraction of total capacity in use."""
    rng, clock, waits = random.Random(seed), 0.0, []
    free_at = [0.0] * servers
    for _ in range(n):
        clock += rng.expovariate(load * servers)
        start = max(clock, heapq.heappop(free_at))
        waits.append(start - clock)
        heapq.heappush(free_at, start + rng.expovariate(1.0))
    waits.sort()
    return sum(waits) / n, waits[int(n * 0.95)]


if __name__ == "__main__":
    print("load   1 server: mean / p95 wait    8 servers: mean / p95 wait")
    for load in (0.5, 0.7, 0.9, 0.95):
        (m1, p1), (m8, p8) = simulate(load, 1), simulate(load, 8)
        print(f"{load:.0%}    {m1:8.2f} s / {p1:6.2f} s       {m8:8.2f} s / {p8:6.2f} s")
