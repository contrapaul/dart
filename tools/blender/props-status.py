#!/usr/bin/env python3
"""Set catalogue status: props-status.py approved id [id ...]"""
import json
import sys
from pathlib import Path

p = Path(__file__).resolve().parents[2] / "art" / "props" / "catalog.json"
d = json.loads(p.read_text())
status, ids = sys.argv[1], set(sys.argv[2:])
for a in d["assets"]:
    if a["id"] in ids:
        a["status"] = status
        ids.discard(a["id"])
p.write_text(json.dumps(d, indent=1) + "\n")
print("unknown:", ids) if ids else print("ok")
