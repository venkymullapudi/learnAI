"""Approximate nearest neighbours on a graph: the idea at the base layer of HNSW."""
import heapq
import random


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def build(points, m, rng):
    """Exact m-nearest links plus a few random long ones. HNSW builds this incrementally."""
    graph = {i: set() for i in range(len(points))}
    for i, p in enumerate(points):
        near = heapq.nsmallest(m + 1, range(len(points)), key=lambda j: dist(p, points[j]))
        for j in [*near[1:], *rng.sample(range(len(points)), 2)]:
            graph[i].add(j)
            graph[j].add(i)
    return graph


def search(points, graph, q, k, ef, start=0):
    first = (dist(q, points[start]), start)
    seen, frontier, best = {start}, [first], [(-first[0], start)]
    while frontier:
        d, i = heapq.heappop(frontier)
        if len(best) == ef and d > -best[0][0]:
            break                                        # nothing left can improve the list
        for j in graph[i] - seen:
            seen.add(j)
            dj = dist(q, points[j])
            if len(best) < ef or dj < -best[0][0]:
                heapq.heappush(frontier, (dj, j))
                heapq.heappush(best, (-dj, j))
                if len(best) > ef:
                    heapq.heappop(best)
    return [i for _, i in sorted((-d, i) for d, i in best)[:k]], len(seen)


if __name__ == "__main__":
    rng = random.Random(5)
    points = [[rng.gauss(0, 1) for _ in range(12)] for _ in range(1500)]
    graph = build(points, m=8, rng=rng)
    queries = [[rng.gauss(0, 1) for _ in range(12)] for _ in range(50)]
    print("exact search compares all", len(points), "vectors")
    for ef in (10, 40, 160):
        hits = visited = 0
        for q in queries:
            truth = set(heapq.nsmallest(10, range(len(points)), key=lambda i: dist(q, points[i])))
            found, n = search(points, graph, q, 10, ef)
            hits += len(truth & set(found))
            visited += n
        print(f"ef={ef:3}  recall@10={hits / 500:.2f}  compared={visited / 50:.0f}")
