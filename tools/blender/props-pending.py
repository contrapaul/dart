#!/usr/bin/env python3
"""List models built since the last look and not approved, with no review
waiting; with --sheet OUT also writes their review sheet(s), 4 rows each:
OUT-1.png, OUT-2.png, ... Remembers the time in art/props/.logs/seen."""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROPS = ROOT / "art" / "props"
seen_file = PROPS / ".logs" / "seen"
seen = json.loads(seen_file.read_text()) if seen_file.exists() else {}
cat = {a["id"]: a for a in json.loads((PROPS / "catalog.json").read_text())["assets"]}
new = []
for i, a in cat.items():
    st = PROPS / i / "stats.json"
    if a["status"] == "approved" or not st.exists() or (PROPS / i / "REVIEW.md").exists():
        continue
    if st.stat().st_mtime > seen.get(i, 0):
        new.append(i)
print(" ".join(new) or "(none)")
if "--sheet" in sys.argv and new:
    out = sys.argv[sys.argv.index("--sheet") + 1]
    for n in range(0, len(new), 4):
        subprocess.run([sys.executable, str(ROOT / "tools/blender/props-sheet.py"), f"{out}-{n // 4 + 1}.png", *new[n:n + 4]], check=True)
    now = time.time()
    for i in new:
        seen[i] = now
    seen_file.write_text(json.dumps(seen))
