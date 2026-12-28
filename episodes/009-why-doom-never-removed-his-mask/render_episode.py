#!/usr/bin/env python3
"""
Episode 009 — "Why Doctor Doom Had Tony Stark's Face" (v2.2 Canon-Hook / Invented-Heart remake).

Modeled on the emotional craft of _HCt6xQemTk + 1LMe8lTgAsM:
  Canon hook (Doom wears Tony Stark's face & hunts Iron Man) -> invented emotional backstory
  (wife + little son with a wooden toy mask lost in a lab explosion) -> devastating Warm-vs-Cold
  contrast (warm glowing cabin with Tony & daughter vs. Doom outside in pouring rain unable to knock)
  -> heartbreaking payoff (sleepy little girl hugs his armor whispering "Daddy?" -> Doom places his
  son's wooden mask in her hands and walks back into the rain).
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import DoomSon, DoomWife, DrDoom, LatveriaChild, TonyVictor  # noqa: E402
from toon_director import Cam, Director, Shot  # noqa: E402
from toon_fx import (K, callout, exclaim, flash_boom, green_lightning, look, rain_overlay,  # noqa: E402
                     sparkle, warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(EP_DIR, hook_text="WHY DOOM HAD TONY'S FACE?", slug="why_doom_never_removed_his_mask")
w, we = D.w, D.we
DUR = D.duration

doom, tony, wife, son, morgan = DrDoom(), TonyVictor(), DoomWife(), DoomSon(), LatveriaChild()

DOOM_ST = dict(s=0.92, sit=0.0, legs_hidden=False, cloak_off=0.0)
TONY_LAB = dict(s=0.90, sit=0.0, legs_hidden=False, outfit="lab", glasses=1.0, scar=0.0)
TONY_DAD = dict(s=0.92, sit=0.0, legs_hidden=False, outfit="tony", glasses=0.0, scar=0.0)
MORGAN_ST = dict(s=1.02, sit=0.0, legs_hidden=False, outfit="morgan", doom_cloak=0.0)

shots = []

# ---------------------------------------------------------------------------
# S1 HOOK & UNMASK (w0-23): Wasteland of shattered Iron Man helmets -> lifts mask -> TONY'S FACE!
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(24, -0.05)
dk = [
    K(0, "stand", "menace", x=540, y=1480, **DOOM_ST),
    K(w(6), "arms_crossed", "menace", dur=0.22),
    K(w(9), "crush_helmet", "menace", dur=0.14, ease="cubic"),
    K(w(15), "unmask_hold", "sad", dur=0.28, mask_off=1.0, scar=1.0, shine=0.7),
    K(w(21), "unmask_hold", "teary", dur=0.32, mask_off=1.0, scar=1.0, shine=1.0),
]
shots.append(Shot("s01_hook_unmask", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="storm"),
                  cams=[Cam(0, 1.66, 540, 1020), Cam(2.1, 1.02, 540, 1140),
                        Cam(w(15), 1.08, 540, 1120), Cam(t1, 1.62, 540, 1040)],
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  overlays=[green_lightning(690, 1060, 860, 820, w(9), 0.75, seed=3)],
                  shakes=[(w(9, 0.04), 14)], trans_in=None))
D.sfx += [{"time": w(9), "type": "thump", "gain": 0.85}, {"time": w(15), "type": "paper_rustle", "gain": 0.55},
          {"time": w(21), "type": "boom", "gain": 0.72}]

# ---------------------------------------------------------------------------
# S2A MIRROR INTACT (w24-28) -> S2B SHATTERED MIRROR PUNCH (w28-34)
# ---------------------------------------------------------------------------
T_PUNCH = w(28, 0.16)
dk_a = [
    K(w(24, -0.05), "stand", "menace", x=370, y=1490, **DOOM_ST, **look(0.35, 0.7)),
    K(w(26), "punch_wind", "menace", dur=0.18, x=380, y=1490, **look(0.35, 0.7)),
]
shots.append(Shot("s02a_mirror", w(24, -0.05), T_PUNCH, tod="night", set="doom_mirrors", set_kw=dict(cracked=False),
                  cams=[Cam(w(24, -0.05), 1.06, 540, 1120), Cam(T_PUNCH, 1.16, 520, 1100)],
                  actors=[ActorTrack(doom, dk_a, z=2, seed=3)], trans_in="tear_slide_lr"))

dk_b = [
    K(T_PUNCH, "punch_mirror", "menace", x=390, y=1490, **DOOM_ST, **look(0.35, 0.7)),
    K(w(31), "drop_rain", "grief", dur=0.35, x=390, y=1490, head_tilt=8, **look(0.3, 0.6)),
]
shots.append(Shot("s02b_mirror_crack", T_PUNCH, w(35, -0.05), tod="night", set="doom_mirrors", set_kw=dict(cracked=True),
                  cams=[Cam(T_PUNCH, 1.24, 520, 1080), Cam(w(35, -0.05), 1.38, 520, 1060)],
                  actors=[ActorTrack(doom, dk_b, z=2, seed=3)],
                  screen_fx=[callout("CRACK!", 670, 620, T_PUNCH, 1.0, 8)],
                  shakes=[(T_PUNCH, 20)], trans_in=None))
D.sfx += [{"time": T_PUNCH, "type": "boom", "gain": 0.9}, {"time": T_PUNCH + 0.04, "type": "thump", "gain": 0.85}]

# ---------------------------------------------------------------------------
# S3A HAPPY LAB FAMILY (w35-53) -> S3B POST-EXPLOSION GRIEF (w53-65)
# ---------------------------------------------------------------------------
T_BLAST = w(53, 0.12)
vk_a = [
    K(w(35, -0.05), "wave_happy", "happy", x=540, y=1480, **TONY_LAB),
    K(w(41), "stand", "joy_closed", dur=0.22, blush=0.3, **look(-0.3, -0.6)),
    K(w(46), "stand", "laugh", dur=0.2, **look(0.3, 0.6, 0.2)),
    K(w(51), "shock_blast", "shock", dur=0.14, ease="back"),
]
wfk = [
    K(w(35, -0.05), "hands_heart", "happy", x=275, y=1480, s=0.88, sit=0.0, **look(0.35, 0.7)),
    K(w(51), "shock", "shock", dur=0.14, ease="back"),
]
snk = [
    K(w(35, -0.05), "hold_mask", "happy", x=790, y=1475, s=1.05, sit=0.0, **look(-0.3, -0.6)),
    K(w(47), "cheer_mask", "laugh", dur=0.16, ease="back", wear_mask=1.0),
]
shots.append(Shot("s03a_happy_lab", w(35, -0.05), T_BLAST, tod="day", set="doom_throne", set_kw=dict(lab=True),
                  flashback=0.52,
                  cams=[Cam(w(35, -0.05), 1.04, 540, 1140), Cam(w(47), 1.14, 580, 1150), Cam(T_BLAST, 1.24, 540, 1140)],
                  actors=[ActorTrack(wife, wfk, z=1, seed=5), ActorTrack(tony, vk_a, z=2, seed=3),
                          ActorTrack(son, snk, z=3, seed=9)],
                  overlays=[warm_sun(0.24), green_lightning(390, 740, 690, 990, w(51), 0.9, seed=7),
                            flash_boom(w(52, 0.15), 0.7)],
                  shakes=[(w(52, 0.15), 18)], trans_in="iris_portal", trans_dur=0.5))
D.sfx += [{"time": w(47), "type": "pop", "gain": 0.45}, {"time": w(52, 0.15), "type": "boom", "gain": 0.95}]

vk_b = [
    K(T_BLAST, "kneel_grief", "wail", x=540, y=1490, s=0.92, sit=1.0, legs_hidden=False,
      outfit="lab", glasses=0.0, scar=1.0, tears=0.9, sob=0.7),
    K(w(58), "kneel_grief", "cry", dur=0.3, tears=1.0, sob=0.5, head_tilt=10),
    K(w(63), "kneel_grief", "cry", dur=0.35, tears=1.0, sob=0.4),
]
shots.append(Shot("s03b_lab_aftermath", T_BLAST, w(66, -0.05), tod="night", set="doom_throne", set_kw=dict(lab=True),
                  cams=[Cam(T_BLAST, 1.08, 540, 1180), Cam(w(66, -0.05), 1.62, 540, 1130)],
                  actors=[ActorTrack(tony, vk_b, z=2, seed=3)],
                  overlays=[flash_boom(T_BLAST, 0.42, col=(1.0, 1.0, 1.0))], trans_in=None))
D.sfx += [{"time": w(58), "type": "heartbeat", "gain": 0.58}]

# ---------------------------------------------------------------------------
# S4 WARM GOLDEN CABIN: Tony Stark hugging his laughing little daughter! (w66-79)
# ---------------------------------------------------------------------------
t0, t1 = w(66, -0.05), w(80, -0.05)
tk_dad = [
    K(t0, "stand", "smile", x=370, y=1480, **TONY_DAD, **look(0.35, 0.7)),
    K(w(71), "open_arms", "laugh", dur=0.18, ease="back", blush=0.4, **look(0.35, 0.7)),
    K(w(76), "hug_kid", "joy_closed", dur=0.22, x=410, y=1480, blush=0.55, **look(0.35, 0.7, 0.2)),
]
mk = [
    K(t0, "stand", "happy", x=860, y=1480, **MORGAN_ST, **look(-0.4, -0.8)),
    K(w(73), "run_hug", "laugh", dur=1.0, gait="walk", ease="linear", x=545, y=1480, walk_steps=5, **look(-0.4, -0.8)),
    K(w(77), "hug_armor", "joy_closed", dur=0.18, x=530, y=1480, blush=0.6, **look(-0.4, -0.8, -0.2)),
]
shots.append(Shot("s04_warm_cabin", t0, t1, tod="sunset", set="tony_cabin",
                  cams=[Cam(t0, 1.08, 540, 1150), Cam(w(76), 1.32, 480, 1150)],
                  actors=[ActorTrack(tony, tk_dad, z=2, seed=3), ActorTrack(morgan, mk, z=3, seed=7)],
                  props=[(4, sparkle(470, 1020, w(77), 30))],
                  overlays=[warm_sun(0.32)], trans_in="iris_portal", trans_dur=0.5))
D.sfx += [{"time": t0, "type": "chime", "gain": 0.45}, {"time": w(77), "type": "chime", "gain": 0.55}]

# ---------------------------------------------------------------------------
# S5 SIGNATURE GUT-PUNCH: Outside in pouring rain -> reaches for warm glass -> couldn't knock! (w80-93)
# ---------------------------------------------------------------------------
t0, t1 = w(80, -0.05), w(94, -0.05)
dk = [
    K(t0, "stand", "grief", x=315, y=1490, **DOOM_ST, **look(0.45, 0.85)),
    K(w(86), "reach_glass", "grief", dur=0.45, x=355, y=1490, shine=1.0, **look(0.45, 0.85, -0.1)),
    K(w(92), "drop_rain", "mask_tear", dur=0.45, x=345, y=1490, single_tear=0.9, **look(0.2, 0.4, 0.4)),
]
shots.append(Shot("s05_outside_rain", t0, t1, tod="night", set="tony_cabin", set_kw=dict(outside_rain=True),
                  cams=[Cam(t0, 1.02, 540, 1120), Cam(w(86), 1.16, 520, 1080), Cam(t1, 1.48, 430, 1040)],
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  overlays=[rain_overlay(0.46)], trans_in="tear_slide_rl"))
D.sfx += [{"time": w(86), "type": "paper_rustle", "gain": 0.4}, {"time": w(92), "type": "heartbeat", "gain": 0.62}]

# ---------------------------------------------------------------------------
# S6 EMOTIONAL REFRAME: Kneeling unmasked in crimson wasteland clutching family photo! (w94-108)
# ---------------------------------------------------------------------------
t0, t1 = w(94, -0.05), w(109, -0.05)
dk = [
    K(t0, "kneel_photo", "cry", x=540, y=1485, s=0.95, sit=1.0, legs_hidden=False,
      mask_off=1.0, scar=1.0, tears=0.85, sob=0.4),
    K(w(101), "kneel_photo", "wail", dur=0.35, tears=1.0, sob=0.75),
    K(w(105), "kneel_photo", "cry", dur=0.35, tears=1.0, sob=0.4),
]
shots.append(Shot("s06_reframe_photo", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="crimson"),
                  cams=[Cam(t0, 1.08, 540, 1180), Cam(t1, 1.72, 540, 1110)],
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  trans_in="split", trans_dur=0.5))
D.sfx += [{"time": w(99), "type": "boom", "gain": 0.55}, {"time": w(103), "type": "heartbeat", "gain": 0.6}]

# ---------------------------------------------------------------------------
# S7 THE TWIST: Kicks open Tony's door -> sleepy little girl hugs his armor: "Daddy?" (w109-126)
# ---------------------------------------------------------------------------
t0, t1 = w(109, -0.05), w(127, -0.05)
dk = [
    K(t0, "stand", "menace", x=960, y=1490, **DOOM_ST, **look(-0.45, -0.85)),
    K(w(113), "kick_door", "menace", dur=0.14, ease="cubic", x=760, y=1490, **look(-0.45, -0.85)),
    K(w(118), "stand", "menace", dur=0.22, x=735, y=1490, **look(-0.4, -0.8, 0.25)),
    K(w(122), "shock_freeze", "grief", dur=0.14, ease="back", x=735, y=1490, eye_glow=0.0, shine=1.0,
      **look(-0.4, -0.8, 0.45)),
]
mk = [
    K(t0, "stand", "neutral", x=275, y=1485, **MORGAN_ST, eye_open=0.65, **look(0.4, 0.8)),
    K(w(118), "run_hug", "smile", dur=1.4, gait="walk", ease="linear", x=595, y=1485,
      walk_steps=5, eye_open=0.75, **look(0.4, 0.8, -0.2)),
    K(w(122), "hug_armor", "joy_closed", dur=0.18, x=612, y=1485, blush=0.55, **look(0.4, 0.8, -0.35)),
]
shots.append(Shot("s07_daddy_twist", t0, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
                  cams=[Cam(t0, 1.04, 580, 1160), Cam(w(118), 1.12, 540, 1180), Cam(w(122), 1.38, 635, 1180)],
                  actors=[ActorTrack(doom, dk, z=2, seed=3),
                          ActorTrack(morgan, mk, z=3, seed=7, talk=[(w(126), we(126))])],
                  overlays=[rain_overlay(0.24)],
                  screen_fx=[callout("Daddy?", 455, 800, w(126, -0.05), 1.35, -5)],
                  shakes=[(w(113), 16)], trans_in="tear_slide_lr"))
D.sfx += [{"time": w(113), "type": "thump", "gain": 0.9}, {"time": w(122), "type": "boom", "gain": 0.55},
          {"time": w(126), "type": "chime", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S8 PAYOFF: Places his son's wooden mask in her tiny hands -> walks back into the rain (w127-end)
# ---------------------------------------------------------------------------
t0, t1 = w(127, -0.05), DUR + 0.1
T_HAND_TOY = w(135)
dk = [
    K(t0, "shock_freeze", "grief", x=735, y=1490, **DOOM_ST, shine=1.0, **look(-0.4, -0.8, 0.4)),
    K(w(129), "kneel_give_toy", "grief", dur=0.28, x=710, y=1490, shine=1.0, **look(-0.4, -0.8, 0.2)),
    K(T_HAND_TOY, "kneel_empty", "mask_tear", dur=0.25, x=710, y=1490, single_tear=0.5, **look(-0.4, -0.8)),
    K(w(138), "walk_away", "mask_tear", dur=1.45, gait="walk", ease="linear", x=870, y=1490, walk_steps=4,
      single_tear=1.0, **look(0.3, 0.5)),
]
mk = [
    K(t0, "hug_armor", "smile", x=605, y=1485, **MORGAN_ST, blush=0.5, **look(0.4, 0.8, -0.2)),
    K(w(129), "stand", "surprised", dur=0.22, x=395, y=1485, **look(0.4, 0.8)),
    K(T_HAND_TOY, "hold_wood_mask", "joy_closed", dur=0.22, ease="back", x=395, y=1485, blush=0.7, **look(0.4, 0.8)),
]
shots.append(Shot("s08_wood_mask_rain", t0, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
                  cams=[Cam(t0, 1.38, 635, 1180), Cam(w(129), 1.24, 560, 1190),
                        Cam(w(138), 1.32, 680, 1140), Cam(t1, 1.98, 870, 965)],
                  actors=[ActorTrack(morgan, mk, z=2, seed=7), ActorTrack(doom, dk, z=3, seed=3)],
                  props=[(4, sparkle(395, 1220, T_HAND_TOY, 30))],
                  overlays=[rain_overlay(0.28), exclaim(720, 880, w(128), 0.75, 0.9)],
                  trans_in=None))
D.sfx += [{"time": w(128), "type": "heartbeat", "gain": 0.6}, {"time": T_HAND_TOY, "type": "chime", "gain": 0.68},
          {"time": w(139), "type": "heartbeat", "gain": 0.55}]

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
