title: Durable execution and replay
lessons: 03, 07
summary: How a workflow survives a crash, why its code must be deterministic, and where duplicates can still occur.

## The idea

Ordinary programs keep progress in memory. A durable workflow writes the result of each step to a history. After a crash, another worker runs the same code from the top. Completed steps return their recorded results instead of running again, until the code reaches the first step that has no record.

{{lab:durable_replay}}

The refund ran once, although the workflow function ran twice. The last line shows the main hazard: code that changes while runs are in progress no longer matches their history.

## Why workflow code must be deterministic

Replay only works if the code makes the same decisions each time. These break it:

- reading the clock or a random number directly
- calling a network service outside a recorded step
- iterating over a collection with no fixed order
- reading configuration that may have changed

An LLM call is non-deterministic, so it is always a recorded step. On replay, the workflow reuses the *original* answer and follows the same path.

## The gap that remains

A step does two things: it has an effect, and it records that effect. A crash between them is unavoidable.

```text
call payment API ──► succeeded ──► ✗ crash ──► result never recorded
                                               retry calls the API again
```

No engine can close this gap for an external system. The external call needs an idempotency key derived from the workflow and step, so the second call returns the first result. That is why "exactly once" really means *at-least-once execution with an idempotent effect*.

## Changing code safely

1. **Version branches.** Old runs follow the old path, and new runs the new one.
2. **Pinned workers.** Each run finishes on the build that started it.
3. **Drain.** Stop new runs, let old ones finish, then deploy. This only suits short workflows.

Test a change by replaying saved production histories against the new code before you deploy.

## Waiting for days

A timer or an approval is another entry in the history, so a waiting workflow uses no thread. History grows with every step, though. Long-running loops should periodically start a fresh run that carries over only the current state.

## Compensation

When step 4 of 5 fails permanently, undo the earlier steps in reverse. A compensation is a new action, not a rollback: a refund does not erase the charge. Each compensation must be idempotent too, and some actions, such as a sent email, cannot be undone. Put those last.

## Checkpoints or a workflow engine?

Agent frameworks save *state* after each node. Workflow engines save *events* and add timers, retries, task routing and visibility. Saving state is simpler, and enough when one service owns the whole run.

## Check yourself

An agent records its result after sending an email and crashes between the two. What does the user see, and what prevents it? They see two emails, unless the provider accepts an idempotency key or the send goes through an outbox that removes duplicates.
