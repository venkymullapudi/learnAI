title: Enterprise automation and AIOps
group: Applied systems
summary: Finding use cases worth automating, safe remediation, digital workplace platforms and proving business value.

## Choose work worth automating

Score each candidate on volume, time per case, how clear the correct answer is, how easily an error is noticed and undone, and whether data and APIs exist. Start where volume is high and mistakes are cheap.

Match the tool to the task:

| Task | Best tool |
|---|---|
| Fixed steps, structured input | Script or workflow |
| Prediction from numeric history | Classical machine learning |
| Unstructured text, clear outcome | One LLM call inside a workflow |
| Open-ended investigation | Agent with read-only tools |

Much "AI" demand is met by an API call and a schedule. Saying so builds trust.

## Digital workplace platforms

Virtual desktops and managed endpoints produce large amounts of repetitive support work. In **virtual desktop infrastructure**, a broker assigns users to session hosts, profiles follow the user, and images define what is installed. Common problems have measurable signals:

| Symptom | Useful signals | Possible automation |
|---|---|---|
| Slow logon | Duration of each logon phase, profile size | Find the slow phase, clean the profile |
| Poor session quality | Round-trip time, CPU wait, packet loss | Move the session, advise on the network |
| Capacity shortage | Active sessions, time of day | Scheduled and predictive host scaling |
| Failing endpoint | Crashes, disk health, patch level | Proactive repair or replacement |

## AIOps in four levels

1. **Collect** telemetry with consistent names, owners and dependencies. Everything else depends on this.
2. **Correlate** related alerts into one incident using time and topology.
3. **Assist** by summarising evidence, finding similar incidents and suggesting a runbook.
4. **Remediate** automatically, for known problems with safe fixes.

### Safe remediation

A remediation should check preconditions, act on a small scope, verify the result and stop if it did not help. Set limits, such as at most 5% of hosts per hour, so a faulty rule cannot restart everything.

```python
def remediate(host, checks, fix, budget):
    if not budget.allow(host):                 # rate and blast-radius limit
        return "escalate: budget reached"
    if not checks.still_failing(host):         # the alert may be stale
        return "skipped: recovered"
    if checks.active_sessions(host) > 0:
        return "deferred: users connected"
    fix.apply(host)                            # idempotent, and logged with a change record
    return "fixed" if not checks.still_failing(host) else "escalate: fix did not help"
```

Move from *suggest*, to *act with approval*, to *act alone*. Promote each runbook separately, based on its record.

For scripting, use Python for services and integrations and PowerShell for Windows and Microsoft administration. In both, prefer desired-state operations that are safe to repeat, use managed identities instead of stored passwords, and support a dry run.

## Copilots and assistants

Buy general assistants, and build where your own data or process makes the difference. Before enabling a copilot over company documents, fix **oversharing**: it will find every file a user can technically open. Low-code agents need owners, environments and data policies, or they multiply without control.

## Predictive analytics

Start with a simple baseline such as last week's value, and require a model to beat it. For rare failures, accuracy is misleading: if 1% of devices fail, predicting "no failure" scores 99%. Use precision and recall, and choose the threshold by comparing the cost of a missed failure with that of a needless repair.

## Prove value

```text
net value = (hours saved × realistic share reused × hourly cost)
          + losses avoided − build − run − support − change management
```

Record a baseline before launch and use a comparison group where you can. Separate cash savings from time returned to people, since finance will. Report adoption and quality beside savings, and retire what is not used.

## Leading the programme

- Keep a portfolio: a few quick wins, a few strategic bets and shared platform work.
- Fund in stages, with evidence required for the next stage.
- Give reusable parts an owner: connectors, identity, evaluation, monitoring.
- Involve the people who do the work. They know the exceptions and will decide whether it is used.
- For executives, lead with the decision you need, then outcome, risk and cost. Put architecture in the appendix.

Q: How do you prioritise twenty AI ideas?
A: Score value, feasibility and risk with the business owners. Remove those without data, an owner or a measurable outcome. Pick two or three with different risk profiles and set stop conditions. I would share the scoring openly, so that a "no" is understood.

Q: An automated fix made an outage worse. What changes?
A: First stop the automation. Then add what was missing: a limit on scope, a precondition, or verification between batches. Return that runbook to approval mode until it earns its autonomy back. Review similar runbooks for the same gap.

## Practice

Take one repetitive task you know. Measure ten real cases, write the precondition and verification checks, and estimate net value with a pessimistic adoption rate.
