#!/usr/bin/env python3
"""
toon_words.py — Print beats + indexed word timings for staging (acting keys use these indices).

    .venv/bin/python3 engine/toon_words.py episodes/006-why-nobita-always-lost
"""
import json
import os
import sys


def main():
    ep = sys.argv[1] if len(sys.argv) > 1 else "."
    vt = json.load(open(os.path.join(ep, "audio", "voice_timing.json"), encoding="utf-8"))
    print(f"duration {vt['duration']:.2f}s, {len(vt['words'])} words")
    words = vt["words"]
    for b in vt["beats"]:
        idx = [i for i, wd in enumerate(words) if b["start"] - 0.05 <= wd["start"] < b["end"]]
        print(f"\n== {b['id']}  {b['start']:.2f}-{b['speech_end']:.2f}s")
        print("   " + "  ".join(f"{i}:{words[i]['word']}@{words[i]['start']:.2f}" for i in idx))


if __name__ == "__main__":
    main()
