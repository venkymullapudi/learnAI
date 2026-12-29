"""A bounded agent loop: limits, tool contracts, approval, idempotency, checkpoints.

FakeModel stands in for an LLM so the control flow can be tested deterministically.
"""
import hashlib
import json

LEDGER = {}  # idempotency key -> result; a real system uses a database


def lookup_order(order_id):
    return {"order_id": order_id, "status": "damaged", "amount": 40}


def refund(order_id, amount, idempotency_key):
    if idempotency_key not in LEDGER:          # a replay returns the first result
        LEDGER[idempotency_key] = {"refunded": amount, "order_id": order_id}
    return LEDGER[idempotency_key]


TOOLS = {
    "lookup_order": {"fn": lookup_order, "required": {"order_id"}, "writes": False},
    "refund": {"fn": refund, "required": {"order_id", "amount"}, "writes": True},
}


class FakeModel:
    script = [
        {"tool": "lookup_order", "args": {"order_id": "A7"}},
        {"tool": "refund", "args": {"order_id": "A7"}},                 # bad: no amount
        {"tool": "refund", "args": {"order_id": "A7", "amount": 40}},
        {"final": "Your order arrived damaged, so 40 has been refunded."},
    ]

    def __call__(self, messages):
        turns = sum(m["role"] == "assistant" for m in messages)
        return self.script[turns], 100          # (decision, tokens used)


def call_tool(run_id, step, call, approve):
    tool = TOOLS.get(call["tool"])
    if tool is None:
        return {"error": "unknown_tool", "allowed": sorted(TOOLS)}
    missing = tool["required"] - call["args"].keys()
    if missing:                                 # tell the model how to fix it
        return {"error": "invalid_args", "missing": sorted(missing)}
    args = dict(call["args"])
    if tool["writes"]:
        if not approve(call):
            return {"error": "denied_by_reviewer"}
        raw = json.dumps([run_id, step, call], sort_keys=True)
        args["idempotency_key"] = hashlib.sha256(raw.encode()).hexdigest()
    return tool["fn"](**args)


def run(run_id, task, model, approve, max_steps=6, max_tokens=2000, checkpoint=None):
    state = checkpoint or {"step": 0, "tokens": 0,
                           "messages": [{"role": "user", "content": task}]}
    while state["step"] < max_steps:
        decision, used = model(state["messages"])
        state["tokens"] += used
        if state["tokens"] > max_tokens:
            return "stopped: token budget", state
        state["messages"].append({"role": "assistant", "content": decision})
        if "final" in decision:
            return decision["final"], state
        result = call_tool(run_id, state["step"], decision, approve)
        state["messages"].append({"role": "tool", "content": result})
        state["step"] += 1                      # persist `state` here to be resumable
    return "stopped: step limit", state


if __name__ == "__main__":
    answer, state = run("run-1", "My order A7 is damaged", FakeModel(), lambda c: True)
    for m in state["messages"]:
        print(f"{m['role']:9} {json.dumps(m['content'])}")
    run("run-1", "My order A7 is damaged", FakeModel(), lambda c: True)   # full replay
    print("refunds issued after replay:", len(LEDGER))
    print(run("run-2", "loop", FakeModel(), lambda c: True, max_steps=2)[0])
