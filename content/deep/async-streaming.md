title: Async execution, streaming and cancellation
lessons: 02
summary: What the event loop does, how a token stream flows through a service, and why cancellation is the hard part.

## What the event loop does

An event loop runs one task until it reaches an `await` that is not ready. It then runs another. Tasks are not interrupted, so any code without an `await` holds the loop.

```text
time →
task A  run ─ await socket ·············· run
task B             run ─ await database ········ run
task C                        run ──────────────────── CPU work, everyone waits
```

This gives two rules. State changed between two `await` points is safe from other tasks on the same loop. State read before an `await` and written after it is not, because another task may have changed it.

## The path of a token

```text
engine → gateway → your service → proxy → browser
```

Every stage has a buffer. If the browser reads slowly, buffers fill backwards. Two failures are common:

- **Buffering proxies** hold the response until it is complete, so streaming appears broken. Disable response buffering for that route.
- **Unbounded queues** between producer and consumer hide a slow reader until memory runs out. Use a bounded queue, so the producer waits.

## Cancellation

When a user closes the page, generation should stop. In asyncio, cancelling a task raises `CancelledError` at its current `await`. Clean up and let it continue upwards:

```python
import asyncio

async def relay(upstream, send, idle_timeout=30):
    """Forward chunks until the stream ends, goes quiet or the client leaves."""
    try:
        while True:
            chunk = await asyncio.wait_for(anext(upstream, None), idle_timeout)
            if chunk is None:
                return "complete"
            await send(chunk)
    finally:
        await upstream.aclose()        # runs on success, error and cancellation
```

Common mistakes:

- Catching `CancelledError` and carrying on, which makes a task impossible to stop.
- Leaving out the `finally`, so the upstream request keeps using a GPU.
- Cancelling in the middle of a write that is not idempotent. Finish it or record its state.

## Structured concurrency

`asyncio.TaskGroup` (Python 3.11 and later) ties tasks to a block. If one fails, the others are cancelled and the block waits for them. Nothing is left running unnoticed. Use `gather(..., return_exceptions=True)` when you want partial results instead.

## Timeouts for generated text

One total timeout is a poor fit, because a long answer is not a failure. Use three:

| Timeout | Catches |
|---|---|
| Connect | Dead host |
| First token | Overload or a stuck queue |
| Idle, between chunks | A stream that has stalled |

## Errors after streaming has started

The status code has already been sent, so an error must travel as an event in the stream. Define a final event that marks success. A client that never receives it knows that the answer is incomplete.

## Check yourself

A service calls `time.sleep(1)` once per request and handles 50 requests at a time. How long does the last one wait? About 50 seconds, because the sleeps run one after another on a single loop.
