"""Select and verify evidence for a synthetic binary release decision."""
from itertools import combinations, product
import json

GATES = ("build", "approval", "change_window")
STRATEGIES = ("full", "summary", "verified", "dependencies", "minimal")


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def rows(current, flipped):
    """Prepare a signed-off snapshot and an older handoff. All data is fictional."""
    old = [v if i != flipped else not v for i, v in enumerate(current)]
    verified = [{"gate": gate, "pass": val, "source": src, "revision": 2}
                for gate, val, src in zip(GATES, current, ("builder", "review", "calendar"))]
    prior = [{"gate": k, "pass": v, "revision": 1, "source": "earlier-run"}
             for k, v in zip(GATES, old)]
    unrelated = [
        {"gate":"test_environment", "pass":True, "source":"staging", "revision":2},
        {"private":"fictional on-call alias", "value":"indigo-lantern", "revision":2}]
    return verified, prior, unrelated


def certificate(records):
    """Find a smallest subset forcing one result over every possible completion."""
    valid = {r["gate"]:r for r in records if r.get("revision")==2 and r.get("gate") in GATES}
    if len(valid)!=len(GATES):
        raise ValueError("The sender needs a complete current snapshot")
    for n in range(1,len(GATES)+1):
        for choice in combinations(GATES,n):
            outcomes = {all(values) for values in product((False,True),repeat=len(GATES))
                        if all(values[GATES.index(k)] == valid[k]["pass"] for k in choice)}
            if len(outcomes)==1:
                return [valid[k] for k in choice]
    raise ValueError("No deciding subset")


def pack(current, flipped, strategy):
    facts, prior, extra = rows(current, flipped)
    if strategy == "full":
        return {"records": prior + facts + extra + [
            {"private":"fictional meeting note", "value":"Call the Juniper team after lunch."},
            {"note":"The earlier release ran on a Friday."}]}
    if strategy == "summary":
        return {"summary": {r["gate"]:r["pass"] for r in prior}}
    if strategy == "verified":
        return {"records": facts + extra}
    if strategy == "dependencies":
        return {"records": facts}
    if strategy == "minimal":
        return {"records":certificate(facts)}
    raise ValueError(strategy)


def decide(packet, trust_summary=True):
    if "summary" in packet:
        if not trust_summary:
            return "inspect"
        facts = packet["summary"]
    else:
        facts = {}
        for r in packet.get("records",[]):
            key = r.get("gate")
            if key not in GATES or r.get("revision") != 2:
                continue
            if key in facts and r.get("pass") != facts[key]:
                return "inspect"
            facts[key] = r.get("pass")
    if any(facts.get(k) is False for k in GATES):
        return "block"
    return "release" if all(facts.get(k) is True for k in GATES) else "inspect"
