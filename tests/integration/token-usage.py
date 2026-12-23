#!/usr/bin/env python3
"""Read retained Codex snapshots offline. Never print commands or messages."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sys


EVENT_TYPES = {"session_meta", "response_item", "turn_context", "event_msg",
               "compacted", "token_usage_record", "world_state",
               "inter_agent_communication_metadata"}


def require(condition):
    if not condition:
        raise ValueError("invalid or incomplete usage history")


def totals(values):
    result = {key: values[key] for key in ("input", "cached", "output")}
    result["uncached"] = result["input"] - result["cached"]
    return result


def usage(events, before=None):
    previous = None
    for event in events:
        p = event["payload"]
        if event["type"] != "event_msg" or p.get("type") != "token_count" or p.get("info") is None:
            continue
        data = p["info"]["total_token_usage"]
        current = Counter(input=data["input_tokens"], cached=data["cached_input_tokens"],
                          output=data["output_tokens"])
        require(all(type(n) is int and n >= 0 for n in current.values()))
        delta = current.copy()
        delta.subtract(previous or before or {})
        require(min(delta.values()) >= 0 and delta["cached"] <= delta["input"])
        previous = current
    require(previous is not None)
    return previous


def children(events):
    pending = set()
    for event in events:
        p = event["payload"]
        if event["type"] != "response_item":
            continue
        if p["type"] == "function_call" and p.get("name") == "spawn_agent":
            pending.add(p["call_id"])
        if p["type"] == "function_call_output" and p.get("call_id") in pending:
            pending.remove(p["call_id"])
            yield json.loads(p["output"])["task_name"]
    require(not pending)


def summarize(directory, stages):
    histories, sessions, allocated = {}, {}, set()
    total, rows = Counter(), []
    bodies = [f.read_text().strip() for f in (directory / "installed-skills").glob("*/SKILL.md")]
    elapsed = 0
    for stage in stages:
        name = stage["name"]
        require(Path(name).name == name and name not in ("", ".", ".."))
        files = sorted((directory / "stages" / name / "native").glob("*.jsonl"))
        require(files)
        seen = set()
        times = []
        for path in files:
            lines = path.read_bytes().splitlines()
            events = [json.loads(line) for line in lines]
            require(events[0]["type"] == "session_meta")
            require(all(e["type"] in EVENT_TYPES and isinstance(e["payload"], dict)
                        for e in events))
            meta = events[0]["payload"]
            sid, role = meta["id"], meta.get("agent_path") or "/root"
            parent = meta.get("parent_thread_id")
            require(isinstance(sid, str) and sid and sid not in seen)
            require(isinstance(role, str) and sid == sessions.setdefault(role, sid))
            seen.add(sid)
            old, before = histories.get(sid, ([], Counter()))
            require(lines[:len(old)] == old)
            fresh = events[len(old):]
            if not fresh:
                continue
            # Validate the new suffix separately so a stale prefix cannot pay for a turn.
            current = usage(fresh, before)
            delta = current - before
            histories[sid] = lines, current
            total.update(delta)
            commands = [e["payload"].get("item", {}) for e in fresh if e["type"] == "event_msg"]
            reads = sum(body in (item.get("aggregated_output") or "")
                        for item in commands if item.get("type") == "CommandExecution"
                        and item.get("exit_code") == 0 for body in bodies) if bodies else None
            allocated.update((sid, child) for child in children(fresh))
            start, end = [datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00"))
                          for e in (fresh[0], fresh[-1])]
            require(end >= start)
            times.extend((start, end))
            rows.append(dict(stage=name, role=role, session=sid, parent=parent,
                             elapsed_seconds=(end-start).total_seconds(),
                             waits=sum(e["payload"].get("name") == "wait_agent" for e in fresh),
                             timeouts=int(stage["exit_code"] == 124) if role == "/root" else None,
                             full_skill_reads=reads, **totals(delta)))
        duration = (max(times)-min(times)).total_seconds() if times else 0
        elapsed += stage.get("elapsed_seconds", duration)
    require("/root" in sessions)
    actual = {(r["parent"], r["role"]) for r in rows if r["role"] != "/root"}
    require(actual == allocated and all(not r["parent"] for r in rows if r["role"] == "/root"))
    for parent, role in actual:
        require(parent and sessions[role.rsplit("/", 1)[0]] == parent)
    return dict(elapsed_seconds=elapsed, agents=len(histories), rows=rows, **totals(total))


def report(directory):
    stages = json.loads((directory / "stages.json").read_text())
    require(len({s["name"] for s in stages}) == len(stages))
    require(all(type(s["exit_code"]) is int for s in stages))
    result = summarize(directory, [s for s in stages if s["name"] != "migration"])
    migration = [s for s in stages if s["name"] == "migration"]
    if migration:
        result["migration"] = summarize(directory, migration)
    result["usage_complete"] = True
    result["complete"] = all(s["exit_code"] == 0 for s in stages)
    metadata = directory / "attempt.json"
    if metadata.exists():
        attempt = json.loads(metadata.read_text())
        result["revision"] = attempt.get("revision")
        result["protocol"] = {k: attempt.get("protocol", {}).get(k) for k in
                              ("case", "model", "effort", "cli", "fixture", "prompt", "checks")}
    result["last_completed_stage"] = next((s["name"] for s in reversed(stages)
                                           if s["exit_code"] == 0), None)
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(report(Path(sys.argv[1]))))
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError):
        print(json.dumps({"complete": False, "usage_complete": False, "error": "missing or inconsistent evidence"}))
        sys.exit(1)
