#!/usr/bin/env python3
"""
toon_regress.py — Golden-frame regression guard for the toon engine.

The gold-standard look is LOCKED by reference frames rendered from episode 006.
Run this after ANY change to engine/toon_*.py. If frames drift, either the change
was a mistake (revert it) or it is an intentional, user-approved style change
(then re-save goldens with --save and note it in the skill changelog).

    .venv/bin/python3 engine/toon_regress.py            # compare (exit code 1 on drift)
    .venv/bin/python3 engine/toon_regress.py --save     # (re)write goldens — ONLY with user approval
"""
import argparse
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLD_EP = os.path.join(ROOT, "episodes", "006-why-nobita-always-lost", "render_episode.py")
GOLD_DIR = os.path.join(ROOT, "assets", "golden", "006")
GOLD_SIZE = (360, 640)   # compact lossless goldens (~3 MB total for git)
TIMES = [1.2, 4.6, 9.9, 12.5, 17.6, 23.0, 26.5, 31.9, 39.5, 49.8]
TOL_MEAN = 1.5    # mean abs diff (0-255) allowed per frame
TOL_P99 = 40.0    # 99th percentile abs diff allowed per frame


def load_director():
    spec = importlib.util.spec_from_file_location("gold_ep", GOLD_EP)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.D


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    D = load_director()
    os.makedirs(GOLD_DIR, exist_ok=True)
    report, bad = [], 0
    for t in TIMES:
        img = D.frame(t).resize(GOLD_SIZE, Image.LANCZOS)
        path = os.path.join(GOLD_DIR, f"gold_{t:05.1f}.png")
        if a.save:
            img.save(path, optimize=True)
            report.append({"t": t, "saved": path})
            continue
        if not os.path.exists(path):
            print(f"[regress] missing golden {path} — run with --save (user approval required)")
            return 2
        g_im = Image.open(path).convert("RGB")
        if g_im.size != GOLD_SIZE:
            g_im = g_im.resize(GOLD_SIZE, Image.LANCZOS)
        g = np.asarray(g_im, dtype=np.int16)
        c = np.asarray(img.convert("RGB"), dtype=np.int16)
        d = np.abs(g - c)
        mean, p99 = float(d.mean()), float(np.percentile(d, 99))
        ok = mean <= TOL_MEAN and p99 <= TOL_P99
        bad += 0 if ok else 1
        report.append({"t": t, "mean": round(mean, 3), "p99": round(p99, 1), "ok": ok})
        if not ok:
            Image.fromarray(np.concatenate([g, c], axis=1).astype(np.uint8)).save(
                os.path.join(GOLD_DIR, f"DRIFT_{t:05.1f}.png"))
    print(json.dumps(report, indent=1))
    if a.save:
        print(f"[regress] goldens written to {GOLD_DIR}")
        return 0
    print("[regress] PASS — engine output matches the locked look" if bad == 0 else
          f"[regress] FAIL — {bad} frame(s) drifted (see DRIFT_*.png side-by-sides in {GOLD_DIR})")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
