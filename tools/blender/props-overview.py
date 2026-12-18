#!/usr/bin/env python3
"""Write art/props/overview.jpg: every approved model's thumbnail in a grid,
by catalogue order, with its id under it."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
cat = json.loads((ROOT / "art/props/catalog.json").read_text())["assets"]
ids = [a["id"] for a in cat if a["status"] == "approved"]
T, L, COLS = 160, 16, 10
rows = (len(ids) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * T, rows * (T + L)), (196, 200, 206))
d = ImageDraw.Draw(sheet)
for n, i in enumerate(ids):
    x, y = (n % COLS) * T, (n // COLS) * (T + L)
    im = Image.open(ROOT / f"public/models/props/thumbs/{i}.png").convert("RGBA").resize((T, T))
    sheet.paste(im, (x, y), im)
    d.text((x + 4, y + T + 2), i, fill=(30, 30, 40))
sheet.save(ROOT / "art/props/overview.jpg", quality=85)
print(len(ids), "models")
