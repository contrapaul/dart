"""Write public/models/props/index.json, the map builder's library list,
from catalog.json: every entry with status "approved" whose GLB and
thumbnail exist. Run: python3 art/props/make_index.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "public" / "models" / "props"
cat = json.loads((HERE / "catalog.json").read_text())
entries = []
for a in cat["assets"]:
    if a.get("status") != "approved":
        continue
    if not (OUT / f"{a['id']}.glb").exists() or not (OUT / "thumbs" / f"{a['id']}.png").exists():
        print("missing files:", a["id"])
        continue
    entries.append({k: a[k] for k in ("id", "label", "group", "size", "collider", "behaviour", "hitPoints") if k in a})
(OUT / "index.json").write_text(json.dumps({"dart": "dart-props", "version": 1, "entries": entries}, indent=1) + "\n")
print(len(entries), "entries")
