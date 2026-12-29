title: Python services, APIs and SDKs
group: Foundations
summary: Async concurrency, API contracts, SDK and CLI design: the engineering that turns a prototype into something teams can use.

## Choosing a concurrency model

| Work | Use | Reason |
|---|---|---|
| Many slow network calls | `asyncio` | One thread can wait on thousands of sockets |
| A blocking library | Threads | The GIL is released while waiting on I/O |
| CPU-heavy Python | Processes, or native code | On standard builds, the GIL lets one thread run Python bytecode at a time |

Free-threaded Python builds remove the GIL, but check that your libraries support them before relying on it.

LLM services mostly wait on the network, so async fits. The usual failures are blocking the event loop with a synchronous call, and starting unlimited work. Bound both:

```python
import asyncio

async def map_bounded(fn, items, limit=8, timeout=30):
    gate = asyncio.Semaphore(limit)

    async def one(item):
        async with gate:
            return await asyncio.wait_for(fn(item), timeout)

    # return_exceptions keeps one failure from hiding the other results
    return await asyncio.gather(*(one(i) for i in items), return_exceptions=True)
```

The Java equivalents are bounded executors, `CompletableFuture` and virtual threads. In any language, know which operations establish a *happens-before* relationship. Without one, a thread may never see another thread's write.

## API design for AI workloads

- **Stream** when a person is waiting. Server-sent events are enough for one-way tokens. Use WebSocket or WebRTC when both sides send continuously.
- **Return a job** when work outlives a request: `202 Accepted`, a job ID, then polling or a signed webhook.
- **Accept an idempotency key** on every write, so clients can retry safely.
- **Make errors machine-readable.** Include a stable code, whether a retry can help, and a request ID.
- **Use cursor pagination.** Offsets skip or repeat rows when data changes.
- **Version the behaviour as well as the schema.** A new model or prompt can break callers even when the JSON is unchanged.

```json
{
  "error": {
    "code": "context_too_long",
    "message": "Input is 140000 tokens; the limit is 128000.",
    "retryable": false,
    "request_id": "req_7f3a"
  }
}
```

### OpenAI-compatible endpoints

Many serving engines and gateways expose the same `/v1/chat/completions` shape, so clients can switch by changing a base URL. Compatibility is partial. Test tool calls, streaming chunks, usage fields and error formats rather than assuming they match.

## Data validation at the edge

Treat model output like any untrusted input. Parse it into a typed object, reject what does not fit, and send the error back for one bounded repair attempt.

```python
from pydantic import BaseModel, Field, ValidationError

class Triage(BaseModel):
    category: str = Field(pattern="^(billing|access|bug)$")
    urgency: int = Field(ge=1, le=5)

def parse_triage(text: str):
    try:
        return Triage.model_validate_json(text), None
    except ValidationError as error:
        return None, error.json()      # give this to the model once, then fall back
```

## SDKs and CLIs people keep using

A good SDK makes the correct path the short path.

- Provide sensible timeouts, retries with jitter, and pagination helpers.
- Raise typed exceptions and expose the request ID on each.
- Offer sync and async clients with the same method names.
- Deprecate with a warning, a replacement and a date.

A good CLI installs with one command, has a `doctor` command that checks configuration, supports `--json` for scripts, sends errors to stderr and returns meaningful exit codes. Precedence should be predictable: flag, then environment variable, then config file, then default.

Q: A client times out and retries a "create" call. How do you avoid creating two resources?
A: The client sends the same idempotency key on both attempts. The server stores the key with a hash of the request and the result, in the same transaction as the write. A repeat returns the stored result. The same key with a different body is rejected.

Q: Your async service freezes for two seconds at random. What do you check first?
A: A blocking call on the event loop: a synchronous HTTP client, large JSON parsing or CPU work. Turn on asyncio debug mode to log slow callbacks, then move the call to an async library, a thread or a process.

## Practice

Build a small service with one streaming endpoint and one job endpoint. Write a client and a CLI for it. Then kill the server mid-request and check that a retry creates nothing twice.
