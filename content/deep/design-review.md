title: A design review, worked through
lessons: 21
summary: A short proposal for an AI feature, the questions a strong reviewer asks, and how the decision changes.

## The proposal

> We will build an assistant that answers staff questions about internal policy. It will use a vector database and a large model. We estimate six weeks. Accuracy will be above 95%.

It is clear and short, and typical of a first draft. Here is how a review improves it.

## Questions about the problem

- *Who asks, how often, and what do they do today?* If 200 people ask 30 questions a day, a better search page may be enough.
- *What happens when an answer is wrong?* A wrong canteen time and a wrong parental-leave rule have different costs.
- *What does 95% mean?* On which questions, judged by whom, and does "I don't know" count?

After discussion: 2,000 staff ask about 400 questions a day, each taking an average of 12 minutes to resolve. A wrong answer about leave or pay can cause real harm.

## Questions about the design

| Reviewer asks | What it reveals |
|---|---|
| How are document permissions enforced? | They were not considered |
| What happens when two policies conflict? | No effective dates in the data |
| How will you know that it is getting worse? | No evaluation or monitoring plan |
| What if the model provider is down? | No fallback |
| What will it cost at full use? | An estimate is needed |
| Who owns it in a year? | Nobody has been named |

Notice that no question is about which database is best. That choice is easy to change later. Permissions and ownership are not.

## Estimating the cost

```text
400 questions × 6,000 input tokens  = 2.4 million input tokens a day
400 questions × 300 output tokens   = 0.12 million output tokens a day
```

Multiply by current prices. For this volume, the model is likely to cost far less than the people who maintain the content and evaluation. The conclusion: use the better model, and spend the effort on content.

## The revised proposal

> **Decision needed:** approve a four-week pilot for leave and travel policy, for 200 staff.
>
> **Approach:** hybrid search with permission and date filters. Answers cite a source or decline. Pay questions go to a person.
>
> **Evidence:** 150 judged questions, 30 of them unanswerable. Continue if at least 90% of answers are correct and no more than 2% are confidently wrong.
>
> **Stop if:** fewer than 30% of pilot users return in week three.
>
> **Main risk:** outdated documents. The policy team owns a weekly report of stale pages.
>
> **Rejected:** fine-tuning, because it gives no citations and updates slowly. A search page alone, because the answer usually needs two documents combined.

It promises less and is more likely to succeed. Every claim can be checked, and the conditions for stopping were agreed while everyone was calm.

## How the reviewer behaved

- Asked before advising, and started with the problem.
- Separated **blocking** issues (permissions, ownership) from **suggestions** (database, layout).
- Offered to help with the hardest part, the evaluation set.
- Wrote down the decision, the reasons and the date to look again.

## When you disagree

State the other view first, then the specific risk, the evidence and the cheapest test that would settle it: "You want to launch to everyone, because a pilot delays the benefit. My concern is wrong pay answers. If we exclude pay and judge 50 live answers a day for two weeks, I would support a full launch."

If the decision goes the other way, support it publicly, and make sure that the signal you were worried about is being measured.

## Reversible or not

| Easy to reverse, decide quickly | Hard to reverse, slow down |
|---|---|
| Prompt, model, chunk size | Public API shape |
| Internal library | Data collected without consent |
| Dashboard layout | Tenant isolation model |
| Pilot group | Identifiers shared across teams |

## Check yourself

You have ten minutes to review a design. What do you ask? What is the worst thing it can do, how will we notice, and how do we undo it?
