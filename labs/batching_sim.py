"""Static versus continuous batching. One tick = one decode step for the whole batch."""
import random


def static(jobs, slots):
    clock, finished = 0, []
    for i in range(0, len(jobs), slots):
        batch = jobs[i:i + slots]
        clock += max(batch)                       # everyone waits for the longest
        finished += [clock] * len(batch)
    return clock, finished


def continuous(jobs, slots):
    clock, queue, running, finished = 0, list(jobs), [], []
    while queue or running:
        while queue and len(running) < slots:     # refill a slot as soon as it frees
            running.append(queue.pop(0))
        clock += 1
        running = [r - 1 for r in running]
        finished += [clock] * running.count(0)
        running = [r for r in running if r]
    return clock, finished


if __name__ == "__main__":
    random.seed(7)
    jobs = [random.choice([20, 40, 60, 400]) for _ in range(64)]   # output lengths
    for name, fn in [("static", static), ("continuous", continuous)]:
        total, done = fn(jobs, slots=8)
        print(f"{name:11} ticks={total:5}  tokens/tick={sum(jobs) / total:.2f}"
              f"  mean completion={sum(done) / len(done):.0f}")
