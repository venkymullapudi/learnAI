"""Durable execution in miniature: record each result, then replay after a crash."""


class Crash(Exception):
    pass


class Context:
    def __init__(self, history, crash_after=None):
        self.history, self.position, self.crash_after = history, 0, crash_after

    def activity(self, name, fn, *args):
        if self.position < len(self.history):            # replay: reuse the recorded result
            recorded, result = self.history[self.position]
            if recorded != name:
                raise RuntimeError(f"non-deterministic: history has {recorded}, code ran {name}")
        else:
            result = fn(*args)
            self.history.append((name, result))
            if len(self.history) == self.crash_after:
                raise Crash(name)
        self.position += 1
        return result


calls = []


def step(name, value):
    calls.append(name)
    return value


def workflow(ctx):
    order = ctx.activity("load_order", step, "load_order", {"id": "A7", "amount": 40})
    ctx.activity("refund", step, "refund", order["amount"])
    return ctx.activity("notify", step, "notify", "sent")


def edited_workflow(ctx):                                # deployed while runs are in flight
    ctx.activity("check_fraud", step, "check_fraud", True)
    return workflow(ctx)


if __name__ == "__main__":
    history = []
    try:
        workflow(Context(history, crash_after=2))
    except Crash as at:
        print("worker died after:", at)
    print("resumed, result:", workflow(Context(history)))
    print("activities executed:", calls)
    try:
        edited_workflow(Context(history))
    except RuntimeError as error:
        print("unsafe deploy:", error)
