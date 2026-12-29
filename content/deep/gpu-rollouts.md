title: Rolling out models on Kubernetes
lessons: 15
summary: A GPU rollout from pod request to safe rollback, with the timing, probes and failure modes explained.

## What happens when you deploy

```text
new pod created
  → scheduler looks for a node with a free GPU        may wait for a node
  → image pulled                                      often 10 GB or more
  → weights loaded: storage → host → GPU              often the longest part
  → engine starts, compiles or warms up
  → readiness passes, traffic arrives
  → old pod drains and stops
```

Loading 140 GB of weights at 1 GB/s takes 140 seconds. At 5 GB/s from local disk it takes 28. Measure this for your storage, since it determines how quickly you can scale, recover and roll back.

## The surge problem

| Settings | GPUs needed | Capacity during rollout |
|---|---|---|
| `maxSurge: 1, maxUnavailable: 0` | One replica extra | Full |
| `maxSurge: 0, maxUnavailable: 1` | None extra | One replica fewer |

The first is safer but stalls if no GPU is free. The second always proceeds, but it needs spare serving capacity. In a full cluster, choose the second *deliberately* and roll out at a quiet time.

## Three probes, three questions

| Probe | Question | If it fails |
|---|---|---|
| Startup | Has it finished loading? | Restarted after the time limit |
| Readiness | Can it take traffic now? | Removed from the service, not restarted |
| Liveness | Is it permanently stuck? | Restarted |

Be careful with liveness. If it depends on a slow generation, a busy server is killed, its load moves to the others, and they are killed too. Check only that the process responds. A server that answers `/health` before the model can generate is a common cause of errors just after a rollout, so send one real, short request as a warm-up.

## Draining

When a pod is deleted, two things happen at the same time: it receives a stop signal, and it is removed from the service's endpoints. Some requests still arrive for a moment.

1. Wait a few seconds in a `preStop` hook.
2. Stop accepting requests.
3. Finish active streams.
4. Exit before `terminationGracePeriodSeconds`, or be killed.

Set the grace period from the length of your longest normal generation.

## A canary that can decide

Before the rollout, write down:

- **Metrics**: error rate, p95 time to first token, time between tokens, safety flags, a sampled quality score
- **Comparison**: the canary against the *current version over the same period*, not against last week
- **Minimum traffic**: 5% of a small service may be too few requests to show anything
- **Rule**: promote, hold or roll back, without a meeting

A new replica starts with an empty prefix cache, so it is slower at first. Compare it with a freshly started replica of the old version, or allow it to warm up.

## Rollback

Restoring the old version means loading it again. Keep the old replicas running until the new release has survived a peak, or keep its weights on local disk. Anything that changed with the model must return as well: prompt, chat template, tool schemas and stored conversations in the new format. Group them as one release.

## Drivers and nodes

Updating a GPU driver usually means draining the node. Update one node, run a known workload, compare the results and speed, then continue in small groups. Keep the combination of driver, CUDA, engine and model as a tested set. Most "random" failures after an upgrade are an untested combination.

## Check yourself

After a rollout, errors rise for exactly one minute, then stop. What are the likely causes? Requests sent to pods that were stopping, or to pods that reported ready too early. Check draining first, then readiness.
