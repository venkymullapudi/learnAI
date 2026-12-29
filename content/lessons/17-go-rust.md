title: Go and Rust for AI infrastructure
group: Serving
summary: Where each language fits, with the concurrency, gRPC, async and FFI ideas that interviews cover.

## Who does what

| Layer | Typical language | Why |
|---|---|---|
| Models, evaluation, glue | Python | Ecosystem |
| Gateways, controllers, operators | Go | Simple concurrency, fast builds, Kubernetes libraries |
| Tokenizers, schedulers, runtimes | Rust | Speed without garbage-collection pauses, memory safety |
| Kernels | CUDA C++, Triton language | Direct hardware control |

Rewrite a component only when a profile shows that it is the bottleneck.

## Go

A goroutine is a cheap thread managed by the Go runtime. Channels pass values between them. The most important habit is that every goroutine has a defined way to end.

```go
// Fan out to replicas and return the first success. Losers are cancelled.
func first(ctx context.Context, urls []string,
	call func(context.Context, string) (string, error)) (string, error) {

	ctx, cancel := context.WithCancel(ctx)
	defer cancel()

	type result struct {
		body string
		err  error
	}
	results := make(chan result, len(urls)) // buffered, so losers never block
	for _, url := range urls {
		go func() {
			body, err := call(ctx, url)
			results <- result{body, err}
		}()
	}
	var errs []error
	for range urls {
		r := <-results
		if r.err == nil {
			return r.body, nil
		}
		errs = append(errs, r.err)
	}
	return "", errors.Join(errs...)
}
```

This relies on Go 1.22 or later, where each loop iteration has its own `url`. For LLM calls, sending duplicate requests doubles GPU cost, so use it only for cheap or critical ones.

Know these well:

- **Context** carries deadlines and cancellation. When a user disconnects, cancel the generation, or the GPU keeps working for nobody.
- **Races**: run tests with `-race`. Protect shared state with a mutex, or give it one owner.
- **Leaks**: a goroutine blocked on a channel never ends. Watch the count in `pprof`.
- **Profiling**: use `pprof` for CPU, heap and blocking. Reducing allocations in hot paths also reduces garbage-collection work.

### gRPC

gRPC uses Protocol Buffers over HTTP/2 with unary and streaming calls. It suits internal services. Set a deadline on every call. Never reuse a field number. Because connections are long-lived, a layer-4 load balancer sends all of a client's calls to one server: use client-side or proxy-based balancing.

## Rust

**Ownership** gives every value one owner. You may have many shared references *or* one mutable reference, never both. The compiler therefore prevents use-after-free and data races in safe code.

```rust
use std::sync::Arc;
use tokio::sync::Semaphore;

/// Runs a job if there is capacity, and otherwise rejects it immediately.
async fn admit<F, T>(slots: Arc<Semaphore>, job: F) -> Result<T, &'static str>
where
    F: std::future::Future<Output = T>,
{
    let _permit = slots.try_acquire().map_err(|_| "overloaded")?;
    Ok(job.await) // the permit is released when it goes out of scope
}
```

- **Futures do nothing until polled.** Tokio schedules them on worker threads.
- **Never block a worker.** Use `spawn_blocking` for occasional blocking or CPU work, and a dedicated pool for heavy work such as tokenisation.
- **Do not hold a standard mutex guard across `.await`.** It can block other tasks, and usually stops the future from being `Send`.
- **Cancellation is dropping the future.** It can stop at any `.await`, so keep state consistent at each one.
- **FFI** crosses into C or Python. Keep `unsafe` small, document who frees memory, and do not let a panic cross the boundary. PyO3 handles most of this for Python, and lets you release the GIL during long computation.

The snippets show the pattern and leave out surrounding setup.

## Dashboards and playgrounds

Platform roles often expect a small front end. Keep it plain: a React page that calls the same public API as everyone else, streams tokens, shows latency and cost, and links to the trace. Handle loading, empty and error states. Keep provider keys on the server.

Q: How do you apply back-pressure in a streaming gateway?
A: Bound every buffer. If a client reads slowly, stop reading upstream or cancel after a limit, instead of buffering without end. Reject new work early with a retry hint when capacity is full. Make sure that a disconnect cancels the upstream generation.

Q: When would you choose Rust over Go?
A: When tail latency, memory control or embedding in another runtime matters enough to pay for slower development: a tokenizer, a scheduler, a native extension. For a control-plane service that mostly waits on the network, Go is usually the better trade.

## Practice

Write a proxy in Go that streams from an OpenAI-compatible server, records time to first token, limits concurrency and cancels upstream when the client disconnects. Prove the last part with a test.
