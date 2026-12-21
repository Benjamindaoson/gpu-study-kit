"""Offline observation summary. No network or allocation operations."""
import argparse
import hashlib
import json
import os
import re
import time
from pathlib import Path


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:20]


def summarize(snapshot, now, ttl=60):
    source = snapshot.get("source", "UNKNOWN")
    ts = snapshot.get("timestamp")
    fresh = source == "REAL" and type(ts) in (int, float) and 0 <= now - ts <= ttl
    seen, candidates = set(), []
    for g in snapshot["gpus"]:
        node, index = g["node"], g["index"]
        if not isinstance(node, str) or not node.strip() or type(index) is not int or index < 0:
            raise ValueError("Invalid GPU identity")
        if (node, index) in seen:
            raise ValueError("Duplicate GPU identity")
        seen.add((node, index))
        idle = all(type(g.get(k)) in (int, float) and g[k] == 0
                   for k in ("memory_used_mib", "util_pct", "processes"))
        if fresh and idle and g.get("scheduler") == "idle" and g.get("reserved") is False:
            candidates.append([node, index])
    return dict(snapshot_id=digest(json.dumps(snapshot, sort_keys=True, allow_nan=False)),
                source=source, timestamp=ts, fresh=fresh, observed=len(seen),
                candidates_only=candidates, assignment_enabled=False)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--snapshot", type=Path)
    group.add_argument("--demo", action="store_true")
    parser.add_argument("--project")
    parser.add_argument("--thread")
    args = parser.parse_args()
    project = args.project or "gpu-" + digest(str(Path.cwd()))
    window = os.environ.get("CODEX_THREAD_ID")
    thread = args.thread or ("win-" + digest(window) if window else "")
    if not all(re.fullmatch(r"[A-Za-z0-9_-]{1,48}", x) for x in (project, thread)):
        parser.error("Provide a stable --project and a distinct --thread")
    try:
        data = (dict(source="SIMULATED", timestamp=1700000000,
                     gpus=[dict(node="worker-a", index=i) for i in range(4)])
                if args.demo else json.loads(args.snapshot.read_text(encoding="utf-8")))
        result = summarize(data, time.time())
    except (ValueError, KeyError, AttributeError, TypeError, OSError, OverflowError):
        parser.error("Invalid or unreadable snapshot. No allocation allowed.")
    print(json.dumps(dict(project_id=project, conversation_id=thread, **result)))


if __name__ == "__main__":
    main()
