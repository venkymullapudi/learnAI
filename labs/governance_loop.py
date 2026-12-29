"""Lifecycle governance in one file: register -> gate -> route -> monitor -> contain."""
from dataclasses import dataclass, field

POLICY = {  # policy as data: versioned, reviewed and tested like code
    "version": "2",
    "low": {"evidence": {"owner", "eval_report"}, "human_approval": False},
    "high": {"evidence": {"owner", "eval_report", "threat_model", "rollback_plan"},
             "human_approval": True},
}


@dataclass
class System:
    id: str
    version: str
    risk: str
    evidence: set
    approved_by: str = ""
    status: str = "registered"
    audit: list = field(default_factory=list)

    def log(self, event, **detail):
        self.audit.append({"system": f"{self.id}@{self.version}", "event": event, **detail})


def gate(s):
    rule, reasons = POLICY[s.risk], []
    missing = rule["evidence"] - s.evidence
    if missing:
        reasons.append(f"missing evidence: {sorted(missing)}")
    if rule["human_approval"] and not s.approved_by:
        reasons.append("needs human approval")
    s.status = "blocked" if reasons else "approved"
    s.log("gate", policy=POLICY["version"], decision=s.status, reasons=reasons)
    return s.status


def route(s, fallback="human_queue"):
    """The runtime enforces the gate: unapproved or contained systems get no traffic."""
    target = s.id if s.status == "approved" else fallback
    s.log("route", target=target)
    return target


def monitor(s, violation_rate, limit=0.02):
    if violation_rate > limit and s.status == "approved":
        s.status = "contained"
        s.log("contain", violation_rate=violation_rate, limit=limit)


if __name__ == "__main__":
    s = System("claims-helper", "1.4", "high", {"owner", "eval_report", "threat_model"})
    print(gate(s), "->", route(s))
    s.evidence.add("rollback_plan"); s.approved_by = "risk-board"
    print(gate(s), "->", route(s))
    monitor(s, violation_rate=0.05)
    print(s.status, "->", route(s))
    for row in s.audit:
        print(row)
