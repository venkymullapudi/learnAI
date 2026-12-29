title: Policy as code for AI systems
lessons: 19
summary: Designing the data, decisions and enforcement points that make approval and runtime agree.

## Three roles

```text
decision point        evaluates the policy            "is this allowed, and why?"
enforcement point     acts on the answer              pipeline, gateway, tool layer
information point     supplies the facts              registry, evaluation store
```

Keeping these apart means that a rule changes in one place, while many systems enforce it. The policy never fetches its own data. It receives facts, so it can be tested without a network.

## The record behind each decision

```json
{
  "decision_id": "d-9f2",
  "system": "claims-helper",
  "release_digest": "sha256:4be1…",
  "policy_version": "2.3.0",
  "facts": {
    "risk": "high",
    "eval": { "id": "ev-118", "pass_rate": 0.94, "age_days": 6 },
    "data_class": "confidential",
    "model_region": "eu"
  },
  "decision": "deny",
  "reasons": ["high-risk systems need a rollback plan"],
  "expires": "2027-03-31"
}
```

It stores the *facts as they were*, so the decision can be explained a year later, even after the policy and the evaluation have changed. The digest ties the approval to one exact release.

## A policy in Rego

```rego
package ai.release

import rego.v1

default allow := false

allow if count(deny) == 0

deny contains "evaluation is older than 30 days" if input.eval.age_days > 30

deny contains "pass rate is below 0.90" if input.eval.pass_rate < 0.90

deny contains "confidential data must stay in the EU" if {
    input.data_class == "confidential"
    input.model_region != "eu"
}
```

There is a trap here. If `eval` is missing, `input.eval.age_days > 30` is *undefined*, not true. No denial is produced, and the release is allowed. Add a rule for each required fact:

```rego
deny contains "evaluation is missing" if not input.eval
```

Always test with missing, null and unexpected values, and not only with good and bad ones.

## Enforce where it cannot be avoided

| Point | Checks | Weakness alone |
|---|---|---|
| Pull request | Early feedback | Can be bypassed |
| Deployment admission | Digest has a valid approval | Says nothing about later behaviour |
| Gateway | Status on every request | Misses traffic that avoids it |
| Tool layer | Action allowed for this user | Knows only its own tools |

Block direct network routes to models, so that the gateway sees all traffic.

## When the policy service is down

Cache recent decisions with a short lifetime. After that, choose per action: high-risk systems and writes stop, while a low-risk internal tool may continue with an alert. Record the choice as part of the policy, and test it by switching the service off.

## Closing the loop

Monitoring sends an event such as "violation rate above the limit" with the same system ID and digest. That event changes the status in the registry, and the gateway acts on it within seconds. Useful properties to test:

- An unapproved digest receives no traffic.
- Containment takes effect within a stated time.
- Restoring service requires a new decision, not a manual edit.
- Every request can be traced to a decision, and every decision to its evidence.

Avoid automatic containment on noisy signals. Require a minimum number of requests and a sustained breach, or a brief fluctuation will take down a useful system.

## Working across teams

Agree on the *contract* first: the ID format, event schema, status values and who may change them. Each team can then build separately against a shared set of contract tests. Begin with one system travelling the whole loop, even if some steps are manual.

## Check yourself

Every release was approved, yet an audit finds a system using an unapproved model. How? The approval covered the application, while the model was chosen by a runtime setting. Include the model in the release digest, or have the gateway check it for each request.
