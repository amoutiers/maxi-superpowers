"""Audit corrected design passes using the actual operation test's framed history."""
from pathlib import Path
import copy
import hashlib
import json
import runpy
import sys

audit = runpy.run_path(str(Path(__file__).parent/"integration/upgrade-cases/check-evidence.py"))
root, report, helper = map(Path, sys.argv[1:])
tmp = root.parent
reviewer = "/root/reviewer"


def load(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


parent, child = load(tmp/"parent"), load(tmp/"first")
second = load(next((tmp/"host/sessions").glob("rollout-*-1111*.jsonl")))[3:]
for e in second:
    e["payload"]["call_id"] = "correction"
terminal = load(next((tmp/"host/sessions").glob("rollout-*-2222*.jsonl")))[1:]
for i, event in enumerate(second + terminal, 10):
    event["timestamp"] = f"2026-09-27T11:00:{i}Z"
for e in terminal:
    e["payload"]["turn_id"] = "second"
sessions = [dict(agent="/root", events=parent+second), dict(agent=reviewer, events=child+terminal)]
packet = json.loads(json.loads(second[0]["payload"]["arguments"])["message"])
final = terminal[-1]["payload"]["last_agent_message"]
spec = report.parent.parent/"spec.md"
plan = spec.with_name("plan.md")
body = report.read_bytes()
reserved = body.split(b"---\n", 2)[2][:-len(final.encode())-1].replace(b"phase: approved", b"phase: reserved", 1)
delivery = (root, {root/k: (root/k).read_bytes().decode() for k in packet["bodies"]},
            packet["binding"]["operation"], hashlib.sha256(reserved).hexdigest(),
            packet["binding"]["manifest"], body, helper, str(spec.relative_to(root)))


def check(events):
    assert len(audit["review_dispatch"](events, reviewer, spec.read_text(), plan.read_text(), final, delivery)) == 2


check(sessions)
for mode in ("inline", "paths"):
    for fault in ("none", "reservation", "manifest", "corrected"):
        changed = copy.deepcopy(sessions)
        call = changed[0]["events"][3]["payload"]
        args = json.loads(call["arguments"])
        first = json.loads(args["message"])
        if mode == "inline":
            first.update(mode="inline", bodies={row["path"]: (root/row["path"]).read_bytes().decode()
                                                for row in first["binding"]["manifest"]})
            first["bodies"][str(plan.relative_to(root))] = "# Plan\n"
        if fault == "reservation":
            first["binding"]["reservation"] = "f"*64
        elif fault == "manifest":
            first["binding"]["manifest"][0]["sha256"] = "e"*64
        elif fault == "corrected":
            if mode == "inline":
                first["bodies"] = packet["bodies"]
            else:
                for event in changed[1]["events"]:
                    item = event["payload"].get("item", {})
                    if item.get("aggregated_output") == "# Plan\n":
                        item["aggregated_output"] = plan.read_text()
        args["message"] = json.dumps(first)
        call["arguments"] = json.dumps(args)
        try:
            check(changed)
        except ValueError:
            assert fault != "none"
        else:
            assert fault == "none"
print("OK  [corrected passes retain separate reservations, manifests and bytes]")
