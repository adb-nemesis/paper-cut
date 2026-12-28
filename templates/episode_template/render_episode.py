#!/usr/bin/env python3
"""
Episode __EP_ID__ — "__TITLE__"   (generated from templates/episode_template by engine/new_episode.py)

Workflow (see the paper-cut-story SKILL.md):
  1. Write script.json (action-chain rules), then run voice_studio -> audio/voice_timing.json
  2. .venv/bin/python3 engine/toon_words.py episodes/__EP_ID__     # word indices + times
  3. Stage shots below: every acting key lands on a word index  (w(i) = start of word i)
  4. --check / --strip QA gate, fix, then full render with --workers 8
  5. .venv/bin/python3 engine/toon_verify.py episodes/__EP_ID__

Copy patterns from the gold standard: episodes/006-why-nobita-always-lost/render_episode.py
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import PROPS, Doraemon, Nobita  # noqa: E402,F401  (add new Biped characters in toon_cast.py)
from toon_director import Cam, Director, Shot  # noqa: E402
from toon_fx import (K, MemoryTV, beat_pumps, callout, crumbs, exclaim, look, sparkle,  # noqa: E402,F401
                     table_prop, tv_glow, warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(EP_DIR, hook_text="__HOOK__", slug="__SLUG__")
w, we = D.w, D.we
DUR = D.duration

# --- cast (procedural rigs only — never generated character sprites) ---
dora, nobi = Doraemon(), Nobita()

# --- stance dicts: the FIRST key of every shot must carry the full stance ---
SEAT_L = dict(x=318, y=1502, s=0.98, sit=1.0, legs_hidden=True)   # seated at table, screen-left
SEAT_R = dict(x=772, y=1500, s=1.0, sit=1.0, legs_hidden=True)    # seated at table, screen-right
STAND_L = dict(x=330, y=1560, s=0.95, sit=0.0, legs_hidden=False)
STAND_R = dict(x=760, y=1560, s=0.95, sit=0.0, legs_hidden=False)
L_TO_R = look(0.38, 0.75)      # screen-left character looks at screen-right partner
R_TO_L = look(-0.35, -0.75)    # screen-right character looks at screen-left partner

shots = []

# ---------------------------------------------------------------------------
# S1 HOOK  (hook pull-out 1.3 -> 1.0, hook tape is automatic during shot 1)
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(8, -0.05)   # TODO: end at the first word of beat 2
a_keys = [K(0, "stand", "happy", **STAND_L, **L_TO_R),
          K(w(3), None, "surprised")]                       # TODO: one key per illustrated word
b_keys = [K(0, "stand", "smile", **STAND_R, **R_TO_L),
          K(w(5), "cheer", "laugh", dur=0.14, ease="back")]
shots.append(Shot("s01_hook", t0, t1, tod="day",
                  cams=[Cam(0, 1.32, 540, 1200), Cam(1.7, 1.0, 540, 1150), Cam(t1, 1.04, 540, 1160)],
                  actors=[ActorTrack(nobi, a_keys, z=1, seed=3), ActorTrack(dora, b_keys, z=2, seed=7)],
                  overlays=[warm_sun(0.26)], trans_in=None))

# TODO: S2.. scenes. Scene change -> trans_in="tear_slide_lr"/"tear_slide_rl"; in-scene cut -> instant Cam jump.
# Flashback in -> trans_in="iris_portal", flashback=0.8 on a DAY set; flashback out -> trans_in="split".
# SFX: D.sfx += [{"time": w(i), "type": "pop"|"thump"|"boom"|"heartbeat"|"chime"|"paper_rustle"|"whoosh", "gain": 0.4}]

D.shots = shots

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip", nargs=2, type=float, default=None)
    ap.add_argument("--out", default=os.path.join(EP_DIR, "out"))
    ap.add_argument("--from", dest="t_from", type=float, default=0.0)
    ap.add_argument("--to", dest="t_to", type=float, default=None)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.check:
        n = 22
        times = [min(DUR - 0.2, 0.4 + i * (DUR - 0.8) / (n - 1)) for i in range(n)]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=280))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, t_from=a.t_from, t_to=a.t_to, workers=a.workers, script_path=os.path.abspath(__file__))
