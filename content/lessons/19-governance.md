title: AI governance and lifecycle control
group: Applied systems
summary: Connecting registration, automated gates, routing and runtime monitoring into one auditable loop.

## The gap to close

Many organisations review AI systems before launch and monitor them after launch, but nothing connects the two. A form says "approved for internal use", while the running system serves customers with a different model. The engineering goal is a **closed loop**: what was approved is what runs, and what happens at runtime changes the approval.

```text
 intake & registry ──► automated gate ──► router / gateway ──► runtime
        ▲                                      ▲                  │
        │                                      │ contain          ▼
        └──────── re-review ◄──── feedback ◄───┴──────── monitoring
```

## The components and their contracts

| Component | Owns | Provides |
|---|---|---|
| Registry | Identity, owner, purpose, risk tier, versions | A stable system ID and version |
| Gate | Policy evaluation | A signed decision with reasons and expiry |
| Router | Enforcement on live traffic | A record of what actually served each request |
| Monitoring | Signals and thresholds | Alerts linked to system and version |
| Containment | Limit, fall back or disable | A state change that the router obeys |

The most important design choice is **one ID everywhere**. If registry, pipeline, gateway and traces share a system ID and version, traceability is a query. If each team invents its own, it becomes a yearly spreadsheet exercise.

{{lab:governance_loop}}

Notice that the router checks status on every request, containment needs no deployment, and each decision records the policy version that made it.

## Policy as code

Write rules in a versioned, tested form, for example with Open Policy Agent. Automate what can be verified: an owner exists, the evaluation is recent and above its threshold, the data classification matches the model's location, and the deployed digest equals the approved digest. Send judgement to people: purpose, fairness trade-offs, residual risk.

- Return *all* reasons for a block, with how to fix each.
- Roll out new rules in warn-only mode, then enforce them.
- Allow exceptions, each with an approver, a reason and an expiry date.
- Test policies with examples that must pass and examples that must fail.

Match effort to risk. If a low-risk internal tool faces the same process as a high-risk one, teams will avoid registering at all.

## Change after approval

Decide which changes invalidate an approval. A new base model, a new data source, a new tool with write access or a new user group usually should. A wording fix usually should not. Detect changes by comparing the running configuration with the approved one, instead of trusting people to report them.

## Human review that works

People approve almost anything when they see too many requests. Send only uncertain or consequential cases, show the evidence beside the proposed action, and make rejecting as easy as approving. Measure override rate and time per decision, and insert known-bad cases occasionally. Feed the decisions back into evaluation sets.

## Evidence for audit

An auditor asks: which AI systems exist, who approved this one, on what evidence, what changed, and what happened when it failed? Generate that evidence as a by-product of normal work, in an append-only log with restricted access and a retention period.

Frameworks worth knowing:

- **NIST AI RMF**: govern, map, measure and manage. Voluntary, and a useful shared vocabulary.
- **ISO/IEC 42001**: a certifiable management system for AI.
- **EU AI Act**: legal duties by risk level. Amendments adopted in 2026 moved the main high-risk obligations to 2 December 2027 for stand-alone systems and 2 August 2028 for AI built into regulated products. Other duties apply on different dates, so confirm yours with legal counsel.
- **Sector rules**, such as model risk management in finance or validation in pharmaceuticals.

Q: Where would you start if none of this exists?
A: With an inventory taken from gateway traffic, because it shows what is really running. Then assign IDs and owners, and enforce one simple rule at the gateway: unregistered systems get a warning, and later no access. That creates a working loop early, and gates and monitoring can be added to it.

Q: Teams say the gate slows them down. How do you respond?
A: Measure where the time goes. It is usually waiting for people or unclear requirements. Automate evidence collection from CI, give low-risk systems instant approval, and show requirements at the start. Keep the strict path for the few systems that need it.

Q: How do you contain a misbehaving system?
A: Use graded actions agreed in advance: disable a tool, restrict to a user group, route to a fallback or stop completely. Automate the reversible ones on clear thresholds, and have people decide the rest. Restoring service requires a new gate decision.

## Practice

Extend the lab so that approval expires after 90 days and a changed model version returns the system to `registered`. Add tests for both.
