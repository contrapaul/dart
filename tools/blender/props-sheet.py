#!/usr/bin/env python3
"""Stack props previews into one review sheet: props-sheet.py out.png id [id ...]
Each row is art/props/<id>/preview.png (two views) with the id and stats."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

PROPS = Path(__file__).resolve().parents[2] / "art" / "props"
out, ids = sys.argv[1], sys.argv[2:]
rows = []
for i in ids:
    p = PROPS / i / "preview.png"
    if not p.exists():
        continue
    im = Image.open(p).convert("RGB").resize((960, 360))
    st = json.loads((PROPS / i / "stats.json").read_text()) if (PROPS / i / "stats.json").exists() else {}
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 960, 22), fill=(20, 20, 30))
    d.text((6, 5), f"{i}  {st.get('size_m')}  {st.get('tris')} tris  {st.get('glb_bytes', 0) // 1000} KB  {'; '.join(st.get('warnings', []))}", fill=(255, 255, 255))
    rows.append(im)
sheet = Image.new("RGB", (960, 360 * len(rows)), "white")
for n, im in enumerate(rows):
    sheet.paste(im, (0, 360 * n))
sheet.save(out)
print(out, len(rows))
