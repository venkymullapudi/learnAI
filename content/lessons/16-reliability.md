title: Reliability, incidents and cost
group: Serving
summary: SLOs, error budgets, on-call, fallbacks, load and chaos testing, gateways and cost control.

## SLOs for AI services

A **service-level indicator** is a measurement. An **objective** (SLO) is its target over a period. The **error budget** is what remains: 99.5% allows 0.5% of requests to fail.

| Indicator | Example objective over 30 days |
|---|---|
| Availability | 99.9% of valid requests complete |
| Time to first token | 99.5% within 1 s for prompts under 4K tokens |
| Streaming speed | 99% keep the median token gap under 50 ms |
| Quality | At least 95% of sampled answers pass the grounding check |

Group objectives by request type. A 100-token prompt and a 100,000-token prompt should not share a latency target. When the budget runs out, the agreed response is to slow releases and work on reliability.

{{lab:burn_rate}}

A burn rate of 14.4 for one hour uses 2% of a 30-day budget. That justifies waking someone. A slow burn over days should open a ticket. Page on symptoms users feel, not on causes such as a busy GPU.

## Degrade on purpose

Decide the order before the incident:

1. Shed or queue low-priority batch work.
2. Shorten context and output limits.
3. Route to a smaller or cloud model.
4. Serve search results without a generated answer.
5. Hand over to a person, with the context attached.

Test the fallback path regularly with real traffic. Fallbacks that never run are usually broken. Also check that the backup can carry the load: moving all traffic to it at once can cause a second outage.

## The model gateway

A gateway gives applications one endpoint for many models. It handles authentication, quotas per tenant, routing, retries, fallback, usage records and content policy.

- Limit by **tokens** as well as requests, because requests vary in size by a factor of a thousand.
- Respect `Retry-After`. Retry before the first token only. After streaming begins, a retry can duplicate visible text.
- Make routing decisions visible in the trace, including the model that actually answered.
- Test each provider's differences in tool calls, stop reasons and errors.
- The gateway is a single point of failure, so give it a stricter SLO than anything behind it.

## Controlling cost

```text
cost per successful task = total cost of all attempts ÷ tasks completed correctly
```

A cheap model that fails often can cost more than an expensive one that succeeds. In rough order of effort:

1. Remove unnecessary context and cap output length.
2. Order prompts so prefix or prompt caching applies.
3. Batch work that nobody is waiting for.
4. Route easy requests to smaller models, checked by evaluation.
5. Cache whole answers when they are safe to share. Include permissions in the key.
6. Quantise or distil models you host.

Attribute GPU cost by token use, and show idle capacity separately. Otherwise nobody owns the waste.

## Testing under stress

**Load tests** use realistic lengths and arrival rates, and go past the expected peak to learn how the system fails. **Soak tests** run for hours to reveal leaks and fragmentation. **Chaos tests** remove a node, slow a dependency or return malformed output. State the expected behaviour first, limit the affected area and have a stop condition.

## Incidents

One person coordinates, others investigate, and someone communicates. **Mitigate first**: roll back, shift traffic or disable a feature. Find the root cause afterwards.

AI incidents have extra questions. Did the model, prompt, index or policy change? Is it one topic or language? Were unsafe answers shown, and to whom? Keep the traces.

A good review is blameless and specific. It covers impact, timeline, contributing causes, what limited the damage, and actions with owners and dates. "Be more careful" is not an action. "The pipeline rejects an untested chat template" is.

### Service management

Regulated or large organisations record this in an IT service management tool. **Changes** carry a risk level and rollback plan. **Incidents** restore service. **Problems** address causes. The **configuration database** (CMDB) records what runs where: for a model, that means version, owner, data classification, dependencies and hosts. Automate these entries from the pipeline, because manual records go out of date.

Q: How would you set the first SLO for a new AI feature?
A: Start from the user's need, define an indicator measured close to them, and collect a few weeks of data. Set a target slightly better than users would complain about, not the best you have seen. Agree with product on what happens when the budget is spent.

Q: Your model provider has a 40-minute outage. What should happen?
A: The circuit breaker opens, and traffic moves to a tested alternative with adjusted prompts. If that fails, the feature degrades to search or a person. Users see an honest message. Queued writes are safe because they are idempotent. Later, compare what happened with the SLO and rehearse whatever did not work.

Q: How do you design on-call for a small team?
A: Page only for urgent, actionable symptoms, each with a runbook. Share the rotation widely enough to be sustainable, with a clear escalation path and partner support for hardware. Review every page weekly and delete or fix the noisy ones.

## Practice

Write an SLO, two burn-rate alerts and a one-page runbook for a service you know. Ask someone else to follow the runbook without your help.
