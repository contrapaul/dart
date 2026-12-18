#!/usr/bin/env python3
"""Run the props model builders: one Pi (Qwen4 35B A3B) per Blender.

usage: props-run.py [--ports 9876,9877] [--timeout 900] id [id ...]
       props-run.py --queue FILE [--ports ...]

With --queue, each free worker takes the first line of FILE (one id a line)
and the run waits for more lines until FILE holds the single line "stop".

Each id is built (or revised, when art/props/<id>/REVIEW.md exists) by a Pi
run in ~/.pi/agent/props-workers/w<port>, whose project MCP config points
the Blender MCP bridge at the Blender listening on that port
(tools/blender/start-mcp.py). Ids are handed out to whichever worker is
free. Logs go to art/props/.logs/<id>-r<round>.log (gitignored); a review that
was acted on is moved there too, as <id>-review-r<round>.md. Prints one
line per finished id: whether stats.json was rewritten during the run.
"""
import argparse
import fcntl
import queue
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROPS = ROOT / "art" / "props"
WORKERS = Path.home() / ".pi" / "agent" / "props-workers"
LOGS = PROPS / ".logs"

PROMPT = """You are building one 3D model for the DART map builder: id `{id}`.
Read /Users/paul/Documents/GitHub/dart/art/props/README.md (the rules and the kit), then the row for `{id}` in /Users/paul/Documents/GitHub/dart/art/props/catalog.json, then the worked example /Users/paul/Documents/GitHub/dart/art/props/crate-small/build.py.
{review}
Write /Users/paul/Documents/GitHub/dart/art/props/{id}/build.py, check it with kit.dry through the execute_blender_code tool until the numbers are right, then build it with kit.run and fix every warning. Use only the Blender MCP tool to run Blender. Do not edit kit.py, catalog.json or any other model. Keep replies short. End with the short report the README asks for."""

REVIEW = """This is a REVISION. Read /Users/paul/Documents/GitHub/dart/art/props/{id}/REVIEW.md (the reviewer looked at renders of your last build) and the current build.py, and make every change it asks for."""


def run_one(asset_id, port, timeout, provider, model, thinking):
    LOGS.mkdir(exist_ok=True)
    rnd = len(list(LOGS.glob(f"{asset_id}-r*.log"))) + 1
    review = PROPS / asset_id / "REVIEW.md"
    prompt = PROMPT.format(id=asset_id, review=REVIEW.format(id=asset_id) if review.exists() else "")
    (PROPS / asset_id).mkdir(exist_ok=True)
    stats = PROPS / asset_id / "stats.json"
    before = stats.stat().st_mtime if stats.exists() else 0
    log = LOGS / f"{asset_id}-r{rnd}.log"
    cmd = ["pi", "--provider", provider, "--model", model, "--thinking", thinking, "--approve",
           "--exclude-tools", "*affinity*", "--session-id", f"{asset_id}-r{rnd}", "-p", prompt]
    t0 = time.time()
    with open(log, "w") as f:
        try:
            code = subprocess.run(cmd, cwd=WORKERS / f"w{port}", stdout=f, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    built = stats.exists() and stats.stat().st_mtime > before
    if review.exists():
        review.rename(LOGS / f"{asset_id}-review-r{rnd - 1}.md")
    return f"{asset_id}: round {rnd}, port {port}, exit {code}, {'BUILT' if built else 'NOT BUILT'}, {time.time() - t0:.0f} s"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--queue")
    ap.add_argument("--ports", default="9876,9877,9878,9879")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--provider", default="qwen4-machine")
    ap.add_argument("--model", default="qwen4-35b-a3b")
    ap.add_argument("--thinking", default="low")
    a = ap.parse_args()
    q = queue.Queue()
    for i in a.ids:
        q.put(i)

    lock = threading.Lock()

    def take():
        if not a.queue:
            try:
                return q.get_nowait()
            except queue.Empty:
                return None
        while True:
            # Locked across processes too: two runners may share one queue.
            with lock, open(a.queue, "r+") as f:
                fcntl.flock(f, fcntl.LOCK_EX)
                lines = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
                if lines and lines[0] == "stop":
                    return None
                if lines:
                    f.seek(0)
                    f.truncate()
                    f.write("\n".join(lines[1:]) + ("\n" if lines[1:] else ""))
                    return lines[0]
            time.sleep(15)

    def worker(port):
        while True:
            i = take()
            if i is None:
                return
            print(run_one(i, port, a.timeout, a.provider, a.model, a.thinking), flush=True)

    threads = [threading.Thread(target=worker, args=(int(p),)) for p in a.ports.split(",")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


if __name__ == "__main__":
    main()
