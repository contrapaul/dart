#!/usr/bin/env python3
"""Add ids to the runner's queue file, under its lock:
props-queue.py [--front] id [id ...]   (art/props/.logs/queue)
--front puts them first (revisions jump ahead of new models)."""
import fcntl
import sys
from pathlib import Path

q = Path(__file__).resolve().parents[2] / "art" / "props" / ".logs" / "queue"
q.touch()
args = sys.argv[1:]
front = "--front" in args
ids = [a for a in args if a != "--front"]
with open(q, "r+") as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    have = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
    have = [i for i in have if i not in ids]
    lines = ids + have if front else have + ids
    f.seek(0)
    f.truncate()
    f.write("".join(f"{i}\n" for i in lines))
print(len(lines), "queued:", " ".join(lines[:8]), "...")
