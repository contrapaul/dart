"""Builds the game's finished sound files from Paul's raw recordings.

    python3 tools/sounds/build.py            # every take in takes.json
    python3 tools/sounds/build.py --check    # measure only, write nothing

Reads tools/sounds/takes.json: each take is a file in audio-raw/ (gitignored),
the sound ID it plays as, and an optional cut. Each one is cut, trimmed of
silence at both ends with short fades, brought to its ID's level (the loudest
50 ms RMS, the level the synth placeholder had, never louder than the peak
ceiling) and written as public/audio/<ID>-<NN>.mp3. Then each ID's "files"
line in data/sounds.json is rewritten to list them; nothing else in that file
changes. An ID must already be in data/sounds.json (it needs a synth
placeholder for a browser that cannot load the file).

Needs ffmpeg (with libmp3lame) and numpy. Runs on the machine that has the
raw recordings; CI never runs it.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "audio-raw")
OUT = os.path.join(ROOT, "public", "audio")
SOUNDS = os.path.join(ROOT, "data", "sounds.json")
SR = 44100
LEAD_KEEP = 0.008   # seconds kept before the first sound
TAIL_KEEP = 0.04    # seconds kept after the last sound
FADE_IN = 0.003
FADE_OUT = 0.025
QUIET_DB = -45      # below the take's peak by this much counts as silence


def find_raw(name):
    for folder, _, files in os.walk(RAW):
        if name in files:
            return os.path.join(folder, name)
    raise SystemExit(f"{name}: not in audio-raw/")


def load(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32).astype(np.float64)


def db(v):
    return 20 * np.log10(max(v, 1e-12))


def rms50(x):
    w = int(SR * 0.05)
    if len(x) <= w:
        return float(np.sqrt(np.mean(x ** 2)))
    c = np.convolve(x ** 2, np.ones(w) / w, mode="valid")
    return float(np.sqrt(c.max()))


def shape(x):
    """Trims the silence at both ends and fades the edges."""
    peak = np.abs(x).max()
    loud = np.where(np.abs(x) > peak * 10 ** (QUIET_DB / 20))[0]
    if len(loud) == 0:
        raise ValueError("silent take")
    a = max(0, loud[0] - int(LEAD_KEEP * SR))
    b = min(len(x), loud[-1] + int(TAIL_KEEP * SR))
    y = x[a:b].copy()
    fi, fo = int(FADE_IN * SR), min(int(FADE_OUT * SR), len(y) // 2)
    y[:fi] *= np.linspace(0, 1, fi)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y


def write_wav(path, y):
    pcm = np.clip(y, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pcm * 32767).astype("<i2").tobytes())


def encode(y, gain_db, ceiling_db, dest):
    with tempfile.TemporaryDirectory() as tmp:
        # The take at its own level: the gain and the limiter are ffmpeg's,
        # in float, so nothing clips before the limiter sees it.
        src = os.path.join(tmp, "in.wav")
        write_wav(src, y * 0.5)
        limit = 10 ** (ceiling_db / 20)
        chain = f"volume={gain_db + 6.0206:.3f}dB,alimiter=limit={limit:.4f}:level=disabled:attack=1:release=40"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", chain, "-ac", "1", "-ar", str(SR),
                        "-c:a", "libmp3lame", "-q:a", "2", dest], check=True)


def main():
    check = "--check" in sys.argv
    spec = json.load(open(os.path.join(os.path.dirname(__file__), "takes.json")))
    levels, ceiling, max_limit = spec["levels"], spec["peakCeiling"], spec["maxLimitDb"]
    sounds = json.load(open(SOUNDS))["sounds"]
    by_id, report = {}, []
    for take in spec["takes"]:
        sid = take["id"]
        if sid not in sounds:
            raise SystemExit(f"{sid}: not in data/sounds.json; add it (with a synth placeholder) first")
        if sid not in levels:
            raise SystemExit(f"{sid}: no level in takes.json")
        x = load(find_raw(take["raw"]))
        cut = take.get("cut")
        if cut:
            a = int(cut[0] * SR)
            b = len(x) if cut[1] is None else int(cut[1] * SR)
            x = x[a:b]
        y = shape(x)
        peak, loud = db(np.abs(y).max()), db(rms50(y))
        want = levels[sid] - loud
        # Never more limiting than max_limit: past that the take stays quieter.
        gain = min(want, ceiling - peak + max_limit)
        n = len(by_id.setdefault(sid, [])) + 1
        name = f"{sid}-{n:02d}.mp3"
        by_id[sid].append(name)
        report.append((name, take["raw"], len(y) / SR, peak, loud, gain, want - gain))
        if not check:
            os.makedirs(OUT, exist_ok=True)
            encode(y, gain, ceiling, os.path.join(OUT, name))

    for name, raw, dur, peak, loud, gain, short in report:
        note = f"  {short:.1f} dB under its level" if short > 0.05 else ""
        print(f"{name:26} {raw:34} {dur:5.2f}s  pk {peak:6.1f}  rms {loud:6.1f}  gain {gain:+5.1f}{note}")
    if check:
        return

    # Each ID's "files" line, and only that, so the rest of the file keeps
    # its own layout.
    text = open(SOUNDS).read()
    for sid, names in by_id.items():
        # An entry may open with its own "_note" line before "files".
        pattern = re.compile(r'(\n    "' + re.escape(sid) + r'": \{\n(?:      "_note": "[^"\n]*",\n)?      "files": )\[[^\]]*\]')
        text, count = pattern.subn(lambda m: m.group(1) + json.dumps(names), text)
        if count != 1:
            raise SystemExit(f"{sid}: its files line was not found once in data/sounds.json")
    json.loads(text)
    open(SOUNDS, "w").write(text)
    print(f"{sum(len(v) for v in by_id.values())} files for {len(by_id)} sounds in public/audio/")


if __name__ == "__main__":
    main()
