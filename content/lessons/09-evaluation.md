title: Evaluating AI systems
group: Quality
summary: Golden sets, calibrated LLM judges, regression gates in CI, A/B tests and learning from production.

## Why ordinary tests are not enough

The same input can give different valid outputs, and a small prompt change can improve one case and break another. Keep ordinary tests for deterministic code: parsers, permissions, limits. Add evaluations for behaviour, and treat the result as a measurement with uncertainty.

## Build a golden set

Start with 50–100 cases taken from real usage where possible. Include:

- common requests, in proportion to traffic
- rare cases with high impact
- requests that should be refused or escalated
- adversarial inputs
- every serious production failure, added after the fix

Store the input, the expected facts or outcome, tags and a version. Keep a held-out portion that nobody tunes against. Remove personal data before a case enters the set.

## Choose the cheapest reliable grader

1. **Code**: exact match, schema validity, a citation that exists, the correct final database state.
2. **LLM judge**: tone, completeness, support for claims.
3. **People**: ambiguous or high-risk cases, and calibrating the judge.

For agents, grade the **outcome** first: was the refund issued correctly? Then check the trajectory for forbidden actions, wasted steps and cost. Do not demand one exact path, since several may be right.

## Using an LLM as a judge

A judge is a model too, so measure it. Ask a narrow question with a clear rubric and pass/fail labels. Have people label a sample, then compare.

- Report agreement corrected for chance, such as Cohen's kappa. Raw agreement looks high when most cases pass.
- Check precision and recall on *failures*, which are what you need it to catch.
- In pairwise comparisons, swap the order to cancel position bias. Watch for a preference for longer answers and for the judge's own model family.
- Pin the judge's version. Changing the judge means recalibrating.

## Gate a release

Run the baseline and the candidate on the same cases, and compare them case by case.

{{lab:eval_gate}}

The "noisy tie" has the same average score as the baseline. It is still blocked, because the interval includes a loss of more than three points. The answer is more cases or repeated runs, not a lower standard. Safety cases are never averaged away by quality gains.

In CI, run a small fast set on every change and the full set before release. Cache unchanged results, and fail on a comparison with the baseline rather than an arbitrary score.

## Online evaluation

Offline sets cannot predict everything. In production:

- **Shadow** a new version on real traffic without showing its output.
- **Canary** it to a small share, with automatic rollback limits.
- **A/B test** when you need to prove an effect on users. Choose the primary metric, guardrail metrics and sample size *before* starting. Randomise by user, not by message.
- **Sample traces** for judging and human review.
- **Read feedback carefully.** Thumbs-down is sparse and biased. Repeated questions, edits, abandonment and escalations are often stronger signals.

Beware of metrics that can be met by failing. A support agent can raise its containment rate by making it hard to reach a person. Pair it with repeat contacts and satisfaction.

Q: Your offline score improved but users are less happy. What happened?
A: The set may not match real traffic, the metric may reward the wrong thing, or latency may have worsened. Compare the distribution of production requests with the set, read traces from unhappy users, and check whether the judge agrees with them. Then update the set.

Q: How do you test a non-deterministic system in CI?
A: Separate the layers. Unit test deterministic code with a fake model. Run contract tests on tool schemas. Run a behaviour set several times and gate on the pass rate with an interval. Require every critical safety case to pass on every run.

Q: How many cases do you need?
A: It depends on the smallest change you must detect. With 100 cases and an 80% pass rate, the 95% margin on a single score is about ±8 points. Paired comparison on the same cases narrows the difference considerably.

## Practice

Label 40 outputs yourself, then have a judge label them. Compute kappa, read every disagreement, and fix the rubric.
