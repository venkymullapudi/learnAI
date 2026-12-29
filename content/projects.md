Each project produces something you can demonstrate and discuss. Finish a small version end to end before adding more. Use public or invented data.

## Agent platform kit

Build a small library and CLI that lets another developer create an agent with two tools in ten minutes.

- **Include** typed tool definitions, limits, checkpoints, approval for writes, an MCP server and tracing.
- **Prove it** by killing the process halfway through a run. It should resume without repeating a side effect.
- **Show** the quick start, a design document and a video of someone else using it.

## Cited knowledge assistant

Answer questions over a public document set, with sources.

- **Include** hybrid search, reranking, access filters, citation checks and abstention. Collect feedback through a queue with an idempotent consumer.
- **Prove it** with 100 judged questions, including 20 that cannot be answered. Report recall@10, faithfulness and cost per answer.
- **Show** a table of what each change did to those numbers, including changes that did not help.

## Production inference service

Serve an open model behind a gateway. A small model on one rented GPU is enough.

- **Include** infrastructure as code, a pinned release, streaming, token limits, dashboards, SLO alerts and a canary with rollback.
- **Prove it** with a load test at fixed arrival rates. Plot goodput, then repeat with one optimisation.
- **Show** a capacity plan that predicts the GPUs needed for ten times the traffic, and a review of an incident you caused on purpose.

## Voice support agent

Build an agent that handles one support task by voice, such as changing a delivery date.

- **Include** streaming recognition and synthesis, endpointing, barge-in, a rules engine for policy and handover with a summary.
- **Prove it** with 50 simulated calls that include noise, interruptions and mixed language. Report task success, latency at p50 and p95, and false interruptions.
- **Show** a timeline of one turn that explains where each millisecond goes.

## Governance control loop

Connect registration to runtime enforcement for two example AI systems with different risk levels.

- **Include** a registry, policy as code, a gateway that enforces status, monitoring and automatic containment.
- **Prove it** by deploying an unapproved version and by raising the violation rate. Both should be stopped without a deployment.
- **Show** one query that returns the full history of a system, from registration to containment.

## Safe remediation service

Automate one operational fix in a test environment.

- **Include** preconditions, a dry run, a limit on scope, verification, approval mode and an audit log.
- **Prove it** by feeding it a stale alert, a fix that fails and a sudden flood of alerts.
- **Show** a one-page business case with a measured baseline and a pessimistic adoption rate.
