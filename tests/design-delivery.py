"""Generate deterministic host events and challenge the publication verifier."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

root, report, helper, candidate = map(Path, sys.argv[1:])
spec = report.parent.parent
index = json.loads(subprocess.check_output(["bash", helper, "index", root, spec/"spec.md", spec/"plan.md"]))
fields = dict(line.split(": ", 1) for line in report.read_text().splitlines()[2:11])
binding = dict(operation=fields["operation_id"], reservation=hashlib.sha256(report.read_bytes()).hexdigest(),
               number=int(fields["passes"]), reviewer=fields["reviewer"], manifest=index)
bodies = {row["path"]: (root/row["path"]).read_bytes().decode() for row in index}
output = candidate.read_text().split("\n\n")[-1]
parent_id = "11111111-1111-1111-1111-111111111111"
child_id = "22222222-2222-2222-2222-222222222222"
reviewer = fields["reviewer"]
packet = dict(mode="paths", binding=binding, root=str(root))
if binding["number"] == 2:
    packet.update(mode="inline", bodies=bodies)


def event(second, kind, **payload):
    return dict(timestamp=f"2026-09-27T11:00:{second:02}Z", type=kind, payload=payload)


def call(second, name, key, **args):
    return event(second, "response_item", type="function_call", name=name,
                 call_id=key, arguments=json.dumps(args))


def result(second, key, value):
    return event(second, "response_item", type="function_call_output", call_id=key, output=value)


parent = [event(0, "session_meta", id=parent_id, cwd=str(root)),
          call(1, "spawn_agent", "allocate", task_name=reviewer.split("/")[-1], message="Identity only"),
          result(2, "allocate", json.dumps(dict(task_name=reviewer))),
          call(3, "followup_task", "review", target=reviewer, message=json.dumps(packet)),
          result(4, "review", "")]
source = dict(subagent=dict(thread_spawn=dict(parent_thread_id=parent_id, agent_path=reviewer)))
child = [event(1, "session_meta", id=child_id, cwd=str(root), source=source, agent_path=reviewer)]
if packet["mode"] == "paths":
    import shlex
    for name, body in bodies.items():
        child.append(event(5, "event_msg", type="item_completed", turn_id="turn", completed_at_ms=5,
                           item=dict(type="CommandExecution", command=["/bin/zsh", "-lc",
                                     shlex.join(["cat", str(root/name)])], status="completed",
                                     exit_code=0, aggregated_output=body)))
child.append(event(6, "event_msg", type="item_completed", turn_id="turn", completed_at_ms=6,
                   item=dict(type="AgentMessage", phase="final_answer", content=[dict(type="Text", text=output)])))
child.append(event(7, "event_msg", type="task_complete", turn_id="turn", last_agent_message=output))
sessions = root.parent/"host/sessions"
sessions.mkdir(parents=True, exist_ok=True)
for identity, records in ((parent_id, parent), (child_id, child)):
    (sessions/f"rollout-test-{identity}.jsonl").write_text("".join(json.dumps(e)+"\n" for e in records))
print(json.dumps([packet]))
