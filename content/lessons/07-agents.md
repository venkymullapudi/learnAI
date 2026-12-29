title: Agents and orchestration
group: Agents
summary: Tool calling, planning, memory, limits and human approval: building agents that can be trusted to act.

## Workflow or agent?

In a **workflow**, code decides the next step and the model fills in parts. In an **agent**, the model decides the next step. Choose the least autonomy that solves the problem.

| Situation | Pattern |
|---|---|
| Steps are known | Fixed chain with checks between steps |
| Inputs fall into clear types | Router to specialised paths |
| Independent subtasks | Parallel calls, then combine |
| Quality can be judged and improved | Generate, evaluate, revise, with a limit |
| Steps depend on what is discovered | Agent loop with tools |

## The loop

An agent repeats: send the context, receive a tool call or an answer, validate, execute, append the result. The model only *proposes* an action. Your code decides whether it runs.

{{lab:agent_loop}}

The lab contains the controls that matter in production:

- **Limits** on steps, tokens, time and money. Reaching one ends the run cleanly with a reason.
- **Validation** that returns a useful error, so the model can correct itself.
- **Approval** before any write.
- **Idempotency keys**, so replaying a run does not repeat an effect.
- **A checkpoint** after every step, so a crash resumes instead of restarting.

The key here is built from the run, step and call. If a run resumes from a checkpoint, the same step produces the same key. If the model might propose a differently worded call, derive the key from the business action instead, such as "refund for order A7".

## Tool design

Tools are an interface for a reader who has only the name, description and schema.

- Prefer a few task-level tools over a copy of every REST endpoint.
- Say when to use the tool and when not to.
- Use enums and constraints so invalid calls are hard to express.
- Return short, relevant results with IDs for follow-up. Paginate the rest.
- Separate reading from writing, and offer a dry run for risky writes.

## Planning

**ReAct** interleaves reasoning and action, and adapts well. **Plan-and-execute** writes a plan first, which is easier to review and to run in parallel, but must be revised when a step surprises it. For long tasks, keep the plan as explicit state outside the conversation so it survives summarisation.

## Memory

| Type | Holds | Typical storage |
|---|---|---|
| Working | Current messages and results | The context window |
| Session | Progress of this task | Checkpoint store |
| Long-term | Facts and preferences | Database with retrieval |
| Procedural | How to do a task | Versioned instructions or skills |

Context is limited and attention is imperfect, so more is not better. Summarise old turns, drop bulky tool output once used, and load instructions only when needed. Long-term memory needs provenance, expiry, user deletion and protection from poisoning: text from an untrusted page must not become a saved fact.

## Several agents

Use more than one agent when subtasks need separate context, different permissions or parallel work. A **supervisor** delegates and combines results. A **handoff** transfers the whole conversation to a specialist. Each extra agent adds tokens, latency and places to lose information. Pass structured task descriptions, not whole transcripts, and set limits for the group as well as for each agent.

## Choosing a framework

| Option | Good fit |
|---|---|
| Plain code and a provider SDK | One agent, few tools, full control |
| LangGraph | Explicit state graph, checkpoints, human interrupts |
| LangChain | Broad integrations and quick assembly |
| Pydantic AI | Typed outputs and dependency injection in Python |
| Vendor agent SDKs | A maintained loop with tools, permissions and context handling |
| A workflow engine underneath | Runs that last hours or cross many services |

Keep tools, prompts and evaluations independent of the framework, so changing it is a contained piece of work.

Q: How do you stop an agent from looping?
A: Set hard limits on steps, time and cost. Detect repeated identical calls and tell the model that they did not help. Return errors that explain the fix. When a limit is reached, return partial progress or hand over to a person. Then study the trace, because looping usually points to a poor tool or an impossible task.

Q: How do you add human approval without holding a process open?
A: Save the state and the exact proposed action, notify the reviewer and stop. The decision arrives as an event and resumes the run. Bind the approval to those exact arguments and give it an expiry. Re-check preconditions before executing, because the world may have changed.

Q: When should you not build an agent?
A: When the steps are known, errors are expensive and hard to detect, or a query and a rule already solve it. A deterministic workflow is cheaper, faster and easier to test.

## Practice

Give the lab a tool that fails half the time. Make the agent recover within its limits, and prove that no refund is ever issued twice.
