title: Agent state and context engineering
lessons: 07
summary: What fills an agent's context, how errors compound over steps, and how to keep long tasks on course.

## Why long tasks fail

If each step succeeds 95% of the time and nothing is corrected, a 20-step task succeeds `0.95²⁰ = 36%` of the time. At 99% per step it is 82%.

So there are three ways to improve: make steps more reliable, use fewer of them, or *detect and repair* errors. The third is what makes agents practical. A test run, a schema check or reading back the changed record turns a silent error into one the model can fix.

## What fills the context

```text
system instructions      1,500 tokens   every step
tool definitions         6,000          every step
conversation and plan    2,000          grows slowly
tool results            40,000          grows fast    ← usually the problem
```

The whole context is sent again on every step. Twenty steps that each add 2,000 tokens to a base of 10,000 process `20 × 10,000 + 2,000 × (0 + 1 + … + 19) = 580,000` input tokens. Prompt caching lowers the price, but not the distraction.

## Techniques, in the order to try them

1. **Return less.** Give a tool a `fields` or `limit` argument, and return an ID for the full record.
2. **Clear stale results.** Replace an old tool result with a one-line note after it has been used.
3. **Write it down.** Keep the plan, decisions and open questions in a file or state object, and reload them.
4. **Compact.** Summarise older turns near a threshold. Preserve goals, constraints, decisions, exact identifiers and unresolved errors.
5. **Delegate.** Give a sub-agent a clean context for a search, and take back only the conclusion.

Changing early messages breaks the cached prefix, so clear or compact occasionally in larger steps, not a little on every turn.

## State is not the transcript

Keep two things apart:

- **State**: typed fields that code relies on, such as `order_id`, `approved` and `attempts`.
- **Messages**: text for the model.

If a refund limit exists only in the conversation, the model can forget it. If it is in state and checked by the tool, it cannot.

```python
from dataclasses import dataclass, field

@dataclass
class RunState:
    goal: str
    plan: list[str] = field(default_factory=list)
    facts: dict[str, str] = field(default_factory=dict)      # with the source of each
    approvals: dict[str, str] = field(default_factory=dict)  # action hash -> reviewer
    steps_left: int = 20
```

## Several agents: what gets lost

Each handoff is a summary, and a summary drops details. Pass the goal, constraints, known facts with their sources, the expected output format and a budget. Parallel agents work well for *reading*. Parallel *writing* leads to conflicting assumptions, so give one agent ownership of the final result.

## Evaluating the trajectory

Besides the outcome, record wasted steps, repeated calls, errors recovered from and tokens per successful task. If one tool causes most of the retries, improve its description before you change the model.

## Check yourself

An agent follows a constraint for ten steps, then violates it. What do you suspect first? The constraint was lost in compaction or buried under tool output. Move it into state and enforce it in code.
