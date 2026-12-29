title: Back-pressure and memory in Go and Rust
lessons: 17
summary: Bounded pipelines, cancellation that reaches the GPU, and what the garbage collector or ownership costs you.

## The rule

Every queue in a system is bounded, whether you chose the limit or memory did. Choose it. When a stage is full, it must do one of three things: **wait**, **drop** or **reject**.

| Data | Response when full |
|---|---|
| Tokens for a connected user | Wait briefly, then disconnect |
| Metrics and traces | Drop, and count the drops |
| New requests | Reject with a retry hint |
| Billing records | Wait, or write to disk. Never drop |

## A bounded relay in Go

```go
// relay copies chunks to the client. A slow client blocks the reader,
// which stops reading from the engine. It never grows memory.
func relay(ctx context.Context, src <-chan []byte, write func([]byte) error,
	idle time.Duration) error {

	timer := time.NewTimer(idle)
	defer timer.Stop()
	for {
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-timer.C:
			return errors.New("upstream idle")
		case chunk, ok := <-src:
			if !ok {
				return nil
			}
			if err := write(chunk); err != nil {
				return err
			}
			timer.Reset(idle)
		}
	}
}
```

This relies on Go 1.23 or later, where `Reset` cannot leave an old expiry in the channel. The producer that fills `src` must also select on `ctx.Done()`. Otherwise, when `relay` returns early, the producer blocks forever on its next send. That is the most common goroutine leak.

`write` can block too. Set a write deadline on the connection, since the context alone does not interrupt it.

## Cancellation has to reach the GPU

```text
browser closes → HTTP server cancels ctx → relay returns
  → upstream request cancelled → engine aborts the sequence → cache blocks freed
```

Any broken link in this chain means generation continues for nobody. Test it end to end: disconnect a client, and confirm that the engine's count of running requests falls.

## Garbage collection in Go

The collector runs mostly alongside your code, so pauses are short. The real cost is CPU: allocation rate drives how often it runs, and goroutines that allocate heavily are made to help.

- Measure with `go test -bench . -benchmem` and the heap profile.
- Reuse buffers in hot paths. `sync.Pool` helps for short-lived ones, but never keep a reference after returning it.
- Avoid converting repeatedly between `[]byte` and `string`.
- `GOMEMLIMIT` makes the collector work harder near a limit instead of being killed. Set it below the container's limit.

## Ownership in Rust

Rust frees memory when its owner goes out of scope, so there is no collector and no pause. The cost moves to design: you must decide who owns what.

- `&T` borrows, `Arc<T>` shares across tasks, `clone()` copies. A clone of `Arc` or `Bytes` only increments a counter.
- A slice of a `Bytes` value keeps the whole buffer alive. Copy small pieces that you keep for a long time.
- A bounded `tokio::sync::mpsc` channel gives back-pressure: `send().await` waits when it is full.

### Dropped futures

In `tokio::select!`, the branches that lose are dropped at their current `await`. If a losing branch had read half a message into a local buffer, those bytes are lost. Check whether a method is documented as *cancel safe*. If it is not, keep the future alive across loop iterations, or move the work to its own task.

## Choosing limits

Start from time, not from a round number. If a client may lag by half a second and tokens arrive at 60 per second, 30 slots are enough. A larger buffer only delays the moment when you notice the problem.

## Check yourself

Memory grows slowly in a Go gateway, and the heap profile shows many small buffers. What next? Look at the goroutine profile. Thousands blocked on the same channel send point to a missing cancellation path.
