#!/usr/bin/env python3
"""
Episode __EP_ID__ — "__TITLE__"   (generated from templates/episode_template by engine/new_episode.py)

Workflow (v3.1 LOCKED — see SKILL.md):
  1. Write 14-beat snappy script.json, then run ./bin/voice.sh -> audio/voice_timing.json
  2. ./bin/render.sh engine/toon_words.py episodes/__EP_ID__       # word indices + times
  3. Stage shots below with look="v3" (clean cel + smooth 30fps + dynamic cameras + 0.26-0.30s transitions)
  4. --check (30 frames) + --strip QA gate, visually inspect & fix, then render --workers 8
  5. ./bin/render.sh engine/toon_verify.py episodes/__EP_ID__

Benchmarks: episodes/010-why-pikachu-hated-his-pokeball/render_episode.py (Pokemon),
            episodes/011-why-doraemon-never-fixed-his-ears/render_episode.py (Doraemon),
            episodes/012-why-spiderman-never-stops-talking/render_episode.py (Spider-Man).
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import PROPS, Doraemon, Nobita  # noqa: E402,F401
from toon_director import Cam, Director, Shot, beat_cams  # noqa: E402,F401
from toon_fx import (K, anger_vein, beat_pumps, callout, citation_tag, crumbs, drop_bounce, exclaim,  # noqa: E402,F401
                     fg_doorframe, flash_boom, floor_litter, glass_shards, green_lightning, light_shafts,
                     look, mini_scene, polaroid_card, portal_vortex, rain_overlay, reveal_flash,
                     shock_ticks, sign_plate, sparkle, speech_bubble, storm_lightning, warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(EP_DIR, hook_text="__HOOK__", slug="__SLUG__", look="v3", hook_tag="CARTOON HEADCANON")
w, we = D.w, D.we
DUR = D.duration

# --- cast (procedural rigs only — never generated character sprites) ---
dora, nobi = Doraemon(), Nobita()

# --- stance dicts: the FIRST key of every shot must carry the full stance ---
STAND_L = dict(x=330, y=1530, s=0.98, sit=0.0, legs_hidden=False)
STAND_R = dict(x=750, y=1530, s=0.98, sit=0.0, legs_hidden=False)
L_TO_R = look(0.38, 0.75)      # screen-left character looks at screen-right partner
R_TO_L = look(-0.35, -0.75)    # screen-right character looks at screen-left partner

shots = []

# ---------------------------------------------------------------------------
# S01 HOOK (fast Naman pull-out 1.72 -> 1.02 over ~1.8s; hook tape is automatic on shot 1)
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(10, -0.05)   # TODO: end at first word of beat 2
a_keys = [K(0, "stand", "happy", **STAND_L, **L_TO_R),
          K(w(4), None, "surprised", dur=0.18, ease="back")]
b_keys = [K(0, "stand", "smile", **STAND_R, **R_TO_L),
          K(w(6), "cheer", "laugh", dur=0.14, ease="back")]
shots.append(Shot("s01_hook", t0, t1, tod="day",
                  cams=[Cam(0, 1.72, 540, 1020, "linear"), Cam(1.8, 1.02, 540, 1160, "cubic"),
                        Cam(t1, 1.18, 540, 1150, "inout")],
                  actors=[ActorTrack(nobi, a_keys, z=1, seed=3), ActorTrack(dora, b_keys, z=2, seed=7)],
                  overlays=[warm_sun(0.26)], trans_in=None))

# TODO: S02..S14 scenes (~1.8-3.8s each, zero frozen holds).
# Transitions: tear_slide_lr/rl or whip_lr/rl (0.26-0.30s), iris_portal/zigzag_split/split (0.38-0.40s),
#              or None (hard cut on warm-vs-cold contrast!).
# SFX: D.sfx += [{"time": w(i), "type": "pop"|"thump"|"boom"|"heartbeat"|"chime"|"sparkle"|"whoosh"|"riser"|"thunder"|"step"|"glass_crack"|"door_creak", "gain": 0.5}]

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
        n = 30
        times = [min(DUR - 0.15, 0.25 + i * (DUR - 0.5) / (n - 1)) for i in range(n)]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=260))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, t_from=a.t_from, t_to=a.t_to, workers=a.workers, script_path=os.path.abspath(__file__))
