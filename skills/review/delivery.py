"""Verify the complete reserved snapshot against the host-owned Codex journals."""
from datetime import datetime
import os
import shlex
import subprocess
import hashlib
import json
from pathlib import Path
import re
import sys


def require(condition):
    if not condition:
        raise ValueError("invalid or incomplete review delivery")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def headers(bodies):
    # Parse the YAML syntax tree without constructing objects or converting 0008 to a number.
    documents = {}
    for name, body in bodies.items():
        text = body.replace("\r\n", "\n")
        if text.startswith("---\n"):
            header, end, _ = text[4:].partition("\n---\n")
            require(end)
            documents[name] = header
    parser = r"""
require "psych"
require "json"
result = JSON.parse(STDIN.read).transform_values do |header|
  docs = Psych.parse_stream(header).children
  raise unless docs.size == 1 && docs.first.root.mapping?
  fields = {}
  docs.first.root.children.each_slice(2) do |key, value|
    raise unless key.scalar? && key.value != "<<" && !fields.key?(key.value)
    fields[key.value] = case key.value
    when "related_adrs"
      raise unless value.sequence? && value.children.all?(&:scalar?)
      value.children.map(&:value)
    when "status", "supersedes", "superseded_by"
      raise unless value.scalar?
      value.value
    end
  end
  fields
end
puts JSON.generate(result)
"""
    result = subprocess.run(["ruby", "--disable-gems", "-e", parser], input=json.dumps(documents),
                            text=True, capture_output=True)
    require(result.returncode == 0)
    return json.loads(result.stdout)


def snapshot(root, spec, plan, manifest):
    require(spec.resolve(strict=True) == spec and plan.resolve(strict=True) == plan)
    require(spec.name == "spec.md" and plan == spec.with_name("plan.md"))
    require(spec.parent.parent == root/"docs/maxi/specs")
    source = spec.read_bytes()
    entries = {}
    for line in manifest.read_bytes().decode().split("\n")[:-1]:
        name, sha = line.split("\t")
        entries[name] = sha
    for path in spec, plan:
        require(path.resolve(strict=True) == path)
        entries[str(path.relative_to(root))] = digest(source if path == spec else path.read_bytes())
    index, bodies = [], {}
    for name, sha in sorted(entries.items()):
        path = root / name
        raw = path.read_bytes()
        require(path.resolve(strict=True) == path and digest(raw) == sha)
        bodies[name] = raw.decode()
    spec_name = str(spec.relative_to(root))
    metadata = headers({k: v for k, v in bodies.items() if k == spec_name or k.startswith("docs/maxi/adr/")})
    refs = metadata.get(spec_name, {}).get("related_adrs", [])
    require(len(set(refs)) == len(refs) and all(re.fullmatch(r"[0-9]{4}-[a-z0-9-]+", ref) for ref in refs))
    for name, sha in sorted(entries.items()):
        row = dict(path=name, sha256=sha)
        if name.startswith("docs/maxi/adr/"):
            meta = metadata.get(name, {})
            row.update({key: meta.get(key) for key in ("status", "supersedes", "superseded_by")})
            row["applicable"] = Path(name).stem in refs
            if row["applicable"]:
                require(row["status"] == "accepted")
                refs.remove(Path(name).stem)
        index.append(row)
    require(not refs)
    return index, bodies


def timestamp(event):
    stamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
    require(stamp.tzinfo is not None)
    return stamp


def rollout(identity, root):
    require(re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", identity))
    home = Path(os.environ.get("CODEX_HOME", Path.home()/".codex"))
    sessions = home/"sessions"
    require(sessions.is_absolute() and sessions.resolve(strict=True) == sessions)
    require(root != sessions and root not in sessions.parents)
    path, = sessions.rglob(f"rollout-*-{identity}.jsonl")
    require(path.is_file() and path.resolve(strict=True) == path and path.stat().st_nlink == 1)
    records = [json.loads(line, object_pairs_hook=unique) for line in path.read_bytes().splitlines()]
    meta, = [e["payload"] for e in records if e["type"] == "session_meta"]
    require(meta["id"] == identity and meta["cwd"] == str(root))
    return meta, records


def verify(root, locator, binding, bodies, output):
    child_id, call_id = locator.split(":", 1)
    require(call_id.strip())
    parent, events = rollout(os.environ["CODEX_THREAD_ID"], root)
    child, stream = rollout(child_id, root)
    spawn = child["source"]["subagent"]["thread_spawn"]
    reviewer = binding["reviewer"]
    require(child_id != parent["id"] and spawn["parent_thread_id"] == parent["id"])
    require(child["agent_path"] == spawn["agent_path"] == reviewer)
    owner = parent.get("agent_path") or "/root"
    require(reviewer.rpartition("/")[0] == owner)
    calls, results, allocations, dispatches = {}, {}, [], []
    for event in events:
        item = event["payload"]
        if event["type"] != "response_item" or item.get("type") not in ("function_call", "function_call_output"):
            continue
        key = item["call_id"]
        if item["type"] == "function_call_output":
            if key in calls:
                require(key not in results)
                results[key] = event
            continue
        if item["name"] not in ("spawn_agent", "followup_task"):
            continue
        require(key not in calls)
        calls[key] = event
        args = json.loads(item["arguments"], object_pairs_hook=unique)
        target = args.get("task_name") if item["name"] == "spawn_agent" else args.get("target")
        if target not in (reviewer, reviewer.rsplit("/", 1)[1]):
            continue
        if item["name"] == "spawn_agent":
            allocations.append(key)
            continue
        packet = json.loads(args["message"], object_pairs_hook=unique)
        dispatches.append((key, packet))
    allocation, = allocations
    # No later follow-up can supply the verdict for a different dispatch.
    (dispatch, packet) = dispatches[-1]
    require(all(prior["binding"]["operation"] == binding["operation"] and
                prior["binding"]["number"] == 1 and binding["number"] == 2 and
                prior["binding"]["reservation"] != binding["reservation"]
                for _, prior in dispatches[:-1]))
    require(len(dispatches) <= binding["number"])
    require(dispatch == call_id and packet["binding"] == binding and type(packet["binding"]["number"]) is int)
    require(json.loads(results[allocation]["payload"]["output"], object_pairs_hook=unique) == {"task_name": reviewer})
    require(results[dispatch]["payload"]["output"] in ("", '{"status":"running"}', '{"status":"completed"}'))
    start = timestamp(calls[dispatch])
    require(timestamp(calls[allocation]) <= timestamp(results[allocation]) < start <= timestamp(results[dispatch]))
    observed = [e for e in stream if e["type"] == "event_msg" and timestamp(e) > start]
    final, = [e for e in observed if e["payload"].get("type") == "task_complete"]
    verdict, = [e for e in observed if e["payload"].get("item", {}).get("phase") == "final_answer"
                and e["payload"].get("type") == "item_completed"]
    require(observed.index(verdict) < observed.index(final))
    end = timestamp(verdict)
    turn = final["payload"]["turn_id"]
    message = verdict["payload"]["item"]
    require(turn and verdict["payload"]["turn_id"] == turn and end <= timestamp(final))
    require(verdict["payload"].get("completed_at_ms") is not None and message["type"] == "AgentMessage")
    require(final["payload"]["last_agent_message"] == output ==
            "".join(part["text"] for part in message["content"] if part["type"] == "Text"))
    if packet["mode"] == "inline":
        require(packet["bodies"] == bodies)
        return
    require(packet["mode"] == "paths" and packet["root"] == str(root))
    required = {str(root/name): body for name, body in bodies.items()}
    for event in observed[:observed.index(verdict)]:
        payload = event["payload"]
        item = payload.get("item", {})
        if item.get("type") != "CommandExecution" or payload.get("type") != "item_completed":
            continue
        command = item["command"]
        if len(command) != 3 or command[1] not in ("-c", "-lc"):
            continue
        words = shlex.split(command[2])
        if len(words) != 2 or words[0] != "cat" or words[1] not in required:
            continue
        require(timestamp(event) < end and payload["turn_id"] == turn and payload["completed_at_ms"] is not None)
        require(item["exit_code"] == 0 and item["status"] == "completed" and not item.get("truncated"))
        require(item["aggregated_output"] == required.pop(words[1]))
    require(not required)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def main():
    root, spec, plan, manifest, *args = sys.argv[1:]
    index, bodies = snapshot(Path(root), Path(spec), Path(plan), Path(manifest))
    if not args:
        print(json.dumps(index, ensure_ascii=False))
        return
    report, candidate = map(Path, args[:2])
    reserved = report.read_bytes()
    block = dict(line.split(": ", 1) for line in reserved.decode().split("\n")[2:11])
    require(block["phase"] == "reserved" and block["reviewer"] != "unavailable")
    require(block["inputs_sha256"] == digest(Path(manifest).read_bytes()))
    for key, file in (("spec", spec), ("plan", plan)):
        require(block[key + "_sha256"] == digest(bodies[str(Path(file).relative_to(root))].encode()))
    binding = dict(operation=block["operation_id"], reservation=digest(reserved),
                   number=int(block["passes"]), reviewer=block["reviewer"], manifest=index)
    payload = candidate.read_bytes()
    phase = payload.split(b"\n")[5]
    require(phase in (b"phase: approved", b"phase: rejected"))
    prefix = reserved.replace(b"phase: reserved", phase, 1) + b"\n"
    require(payload.startswith(prefix))
    verify(Path(root), args[2], binding, bodies, payload[len(prefix):].decode())


if __name__ == "__main__":
    try:
        main()
    except (OSError, AttributeError, KeyError, TypeError, IndexError, ValueError):
        sys.exit("review delivery proof or snapshot invalid")
