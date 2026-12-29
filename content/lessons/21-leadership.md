title: Technical leadership
group: Applied systems
summary: Architecture decisions, influence without authority, mentoring and using AI coding tools responsibly.

## What changes at staff level and above

A senior engineer solves difficult problems. A staff or principal engineer makes sure the *right* problems are solved across teams, and that the solutions fit together. The work is still technical, and hands-on contribution keeps your judgement credible. More of the result arrives through other people.

## Turning ambiguity into a plan

1. Write the problem in one paragraph, without naming a solution.
2. Identify who is affected and how success will be measured.
3. List constraints, assumptions and unknowns.
4. Test the riskiest unknown with a small prototype.
5. Propose options and recommend one.
6. Split delivery into steps that are each useful alone.

Be explicit about whether a prototype is to be thrown away. Moving to production adds security review, evaluation, observability, load testing, documentation and an owner.

## Decision records

```markdown
# ADR 014: Use hybrid retrieval for the knowledge assistant
Status: accepted            Review: when the corpus passes 10M chunks
## Context
Vector search alone misses error codes, which are 30% of queries.
## Options
A. Vector only      B. Lexical only      C. Hybrid with rank fusion
## Decision
C. Recall@10 rose from 0.71 to 0.89 on 200 judged queries; p95 grew by 40 ms.
## Consequences
Two retrieval paths to tune. The search cluster becomes a critical dependency.
```

The figures are an example. Record the reasons and the rejected options, because future readers can already see what was built. Spend effort in proportion to how hard a decision is to reverse.

## Influence without authority

- Talk to each stakeholder before the meeting. A review should not be where people first hear an idea.
- Restate the other position until its owner agrees with your version.
- Agree on criteria before comparing options.
- Replace opinions with a small experiment when one is affordable.
- If people still disagree, name who decides and by when. Then commit, and note what would reopen the question.
- Give credit publicly, and make the shared path easier than the local one.

Platforms win through adoption. A mandate without a good migration path produces workarounds.

## Working with product and business

Translate in both directions. "Quantise the model" becomes "serve the same quality at a lower cost, after two weeks of checking". Give ranges with assumptions, not false precision. For AI work, promise a measurement date before you promise a quality level.

## Reviews and mentoring

In a design review, ask about failure modes, data ownership, rollout, rollback, cost and operation. Ask questions before offering answers. Mark which comments block and which are preferences.

Mentor by sharing context and handing over real ownership. Agree on where help is available, let people make recoverable mistakes and discuss decisions afterwards. Sponsoring matters too: recommend people for visible work.

Repeated review comments should become a linter rule, template or default. That raises standards without raising effort.

## AI-assisted engineering

Coding assistants make writing code faster, and make careful review more important.

- **Specify first.** Write the behaviour, constraints and acceptance tests, then let the assistant implement.
- **Work in small changes** that a person can really review. The author remains responsible for every line.
- **Check the likely failures**: invented APIs or packages, missing error handling, weak concurrency, tests that repeat the implementation, and permissions wider than needed.
- **Verify by running**, not by reading a confident summary.
- **Limit the agent's access**: a sandbox, narrow credentials and no production secrets.
- **Measure outcomes** such as lead time, defects and review load. Lines of code are not a benefit.

Package what works: repository instructions, reusable skills and review checklists.

## Documentation that gets used

Separate tutorials, how-to guides, reference and explanation. A platform needs a quick start that works in ten minutes, a complete runnable example, limits stated honestly and a place to ask. Test the quick start in CI, because broken examples cost trust quickly.

## Interview stories

Prepare six to eight real examples, each covering situation, your own decision, result with a number, and what you would do differently. Between them, cover:

- a decision made with incomplete information
- a disagreement you resolved, and one you lost
- a production incident
- a project you stopped
- someone you helped to grow
- a standard adopted by several teams

Say "I" for what you did and "we" for what the team did.

Q: Two senior engineers disagree on an architecture and work has stopped. What do you do?
A: Meet each of them to understand what they are optimising for. The dispute is often about unstated priorities. Write down shared criteria, compare both options against them and test the claim that matters most. Set a decision date and owner, record the outcome, and make sure the person whose option was not chosen can see that their concerns are tracked.

Q: How do you raise the bar without becoming a bottleneck?
A: Put standards into templates, automated checks and examples. Teach others to run design reviews. Personally review only decisions that are hard to reverse or cross team boundaries.

## Practice

Write a decision record for a choice you made last year. Include the option you rejected and what would make you change your mind.
