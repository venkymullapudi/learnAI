title: Statistics for evaluation
lessons: 09
summary: Confidence intervals, sample size, paired tests, correcting a judge's errors and common traps.

## A score is an estimate

An evaluation set is a sample of the requests you might receive. A different sample would give a different score.

{{lab:sample_size}}

Three lessons follow:

- 80 out of 100 is compatible with a true rate anywhere from 71% to 87%.
- Passing 20 out of 20 still allows a true rate as low as 84%. "All passed" on a small set is weak evidence of safety. As a rule of thumb, zero failures in n independent cases gives an upper 95% bound of about `3 / n`.
- Running both versions on the *same* cases needs far fewer of them, because most cases behave the same and carry no information about the difference.

## Paired comparison

For each case, only disagreement matters:

|  | New passes | New fails |
|---|---|---|
| **Old passes** | 78 | 2 |
| **Old fails** | 7 | 13 |

The change is `7 − 2 = +5` cases in 100. With only nine disagreements, chance could explain it: a two-sided exact test gives p ≈ 0.18. The result is encouraging, but not proof.

## Independent cases

Ten questions about one document are not ten independent cases. If the document parses badly, all ten fail together. Resample by *document*, conversation or user instead of by row. The interval will be wider, and honest.

Repeated runs of one case measure the model's randomness, not coverage of your traffic. Averaging five runs helps with noisy cases, but it does not turn 50 cases into 250.

## Correcting an imperfect judge

Suppose people labelled a sample, and the judge passes 95% of good answers and correctly fails 70% of bad ones. When it reports 80%, the estimate of the true rate is:

```text
(0.80 + 0.70 − 1) ÷ (0.95 + 0.70 − 1) = 0.77
```

The judge is lenient, so the real rate is lower. This assumes that the judge behaves on new data as it did on the labelled sample. The labelled sample is itself small, so the corrected figure has a wider interval, not a narrower one.

## Traps

- **Many comparisons.** Test 20 prompt variants with no real difference, and at a 5% threshold you expect one false winner. Confirm the winner on held-out cases.
- **Stopping early.** Checking an A/B test daily and stopping at the first significant result inflates false positives. Fix the duration, or use a sequential method.
- **Averages that hide groups.** Report by language, topic and risk. A gain of 2 points overall can include a loss of 15 in one language.
- **Tuning on the test set.** After many rounds, the set measures how well you fitted it. Refresh it.

## Kappa

Two raters who both pass 90% of answers at random agree 82% of the time (`0.9² + 0.1²`). Cohen's kappa subtracts this. It is 0 for chance and 1 for perfect agreement. Read the disagreements as well: a kappa of 0.7 with all errors on safety cases is not acceptable.

## Check yourself

A teammate reports a rise from 82% to 84% on 150 cases. What do you ask? Were they the same cases? How many flipped each way? Was this one of many attempts?
