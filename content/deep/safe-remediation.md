title: Safe automation and measuring its value
lessons: 20
summary: The control loop behind self-healing systems, how automation makes incidents worse, and how to measure what it saves.

## Remediation is a control loop

```text
observe → decide → act → observe again
```

Control loops fail in known ways, and automation inherits them:

| Failure | Example | Guard |
|---|---|---|
| Acting on stale data | Restarting a host that has recovered | Check again just before acting |
| Acting faster than the effect appears | Adding hosts every minute while each takes five to start | Cooldown longer than the delay |
| Two loops in conflict | One adds hosts, one removes idle hosts | One owner per setting |
| A wrong sensor | Monitoring fails, so everything looks down | Stop when many targets fail together |

The last row is the most dangerous. If 40% of hosts suddenly look unhealthy, the *monitoring* is probably broken. A fault that affects one host is a candidate for automation. A fault that affects everything needs a person.

## Limiting the damage

- **Scope**: act on one host, then a few, then more, and verify between groups.
- **Rate**: a maximum per hour across *all* runbooks, not for each one.
- **Capacity floor**: never take the pool below what current users need.
- **Kill switch**: one control that stops all automation, tested regularly.
- **Audit**: what was seen, decided and done, and the result.

## Earning autonomy

| Level | The system | Promote when |
|---|---|---|
| 1 | Suggests | Suggestions match what engineers did, over many cases |
| 2 | Acts after approval | Approvals are rarely changed, and fixes work |
| 3 | Acts, then reports | Success stays high, and harm is near zero |

Use numbers. With 60 successes and no failures, the true failure rate could still be about 5% (the `3 / n` rule in [statistics for evaluation](evaluation-statistics.html)). For a harmless fix that is fine. For one that disconnects users it is not. Return to a lower level after a failure or a platform change.

## Where a language model fits

It is good at reading messy evidence: grouping tickets, summarising logs, finding a similar incident, suggesting a runbook. It should *choose from* tested runbooks with validated parameters, not write new commands to run in production. Log text can contain instructions planted by an attacker, so treat it as untrusted.

## A worked example: slow logons

1. **Measure each phase**: authentication, profile load, policy, application start. One total number cannot be acted on.
2. **Find the pattern**: perhaps 70% of slow logons involve a profile above 5 GB.
3. **Test the cause**: clean 50 randomly chosen large profiles, and compare them with 50 left alone.
4. **Automate**: clean caches when the user is signed out, keep a backup and verify the next logon.
5. **Prevent**: limit what is stored in the profile, so that the runbook is needed less.

The best remediation is one that you can later remove.

## Did it save anything?

Tickets often fall for other reasons, such as a quiet season or a new version. Compare with a group that did not get the automation:

```text
effect = (after − before) in the automated group
       − (after − before) in the comparison group
```

If tickets fell by 30 per 1,000 users where automation ran, and by 12 elsewhere, the effect is 18, not 30. This is *difference in differences*. It assumes that both groups would otherwise have followed the same trend, so choose similar sites.

Then value it carefully. Eighteen tickets at 15 minutes each is 4.5 hours. That is capacity returned to a team, and it becomes a cash saving only if spending actually falls. Subtract the time spent maintaining the automation.

## Check yourself

A runbook succeeds 99% of the time and runs 2,000 times a month. Is it ready for full autonomy? That is 20 failures a month. It depends on what a failure does and whether it is noticed and reversed automatically.
