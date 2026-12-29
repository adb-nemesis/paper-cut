#!/usr/bin/env python3
"""
Episode 009 — v3 "Naman-grade" re-cut (same VO / script as render_episode.py; output -> out_v3/).

What changed vs the v2 cut (10 shots, ~6 s/shot):
  * ~32 visual beats (~1.9 s/beat) via beat_cams(): instant re-framings with slow push drift,
    insert shots (helmets carpet, scar close-up, falling wooden mask, warm window, photo, hands+mask)
  * v3 look: embossed cold-press paper finish, contact shadows, key-light shading, background DOF on close-ups
  * micro-FX: shock ticks, speech bubble "Daddy?", polaroid memory card, sign plate, drop-bounce prop,
    foreground doorframe parallax, floor litter, ambient light
  * transitions: whip pans, zig-zag crack split (explosion), dissolve pose change, iris / tear / split
  * diegetic foley: thunder, glass crack, door creak, riser, steps, sparkle; no caption-rustle spam
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import DoomSon, DoomWife, DrDoom, LatveriaChild, TonyVictor  # noqa: E402
from toon_director import Director, Shot, beat_cams  # noqa: E402
from toon_fx import (K, callout, drop_bounce, fg_doorframe, flash_boom, floor_litter, green_lightning,  # noqa: E402
                     light_shafts, look, mini_scene, polaroid_card, rain_overlay, shock_ticks, sign_plate,
                     sparkle, speech_bubble, warm_sun)
from toon_rig import ActorTrack  # noqa: E402
from cast.dr_doom import draw_wood_mask  # noqa: E402

D = Director(EP_DIR, hook_text="WHY DOOM HAD TONY'S FACE?", slug="why_doom_never_removed_his_mask_v3",
             look="v3", hook_tag="MARVEL HEADCANON")
w, we = D.w, D.we
DUR = D.duration

doom, tony, wife, son, morgan = DrDoom(), TonyVictor(), DoomWife(), DoomSon(), LatveriaChild()
DOOM_ST = dict(s=0.92, sit=0.0, legs_hidden=False, cloak_off=0.0)
TONY_LAB = dict(s=0.90, sit=0.0, legs_hidden=False, outfit="lab", glasses=1.0, scar=0.0)
TONY_DAD = dict(s=0.92, sit=0.0, legs_hidden=False, outfit="tony", glasses=0.0, scar=0.0)
MORGAN_ST = dict(s=1.02, sit=0.0, legs_hidden=False, outfit="morgan", doom_cloak=0.0)


def head_y(y, s, neck=-486, up=115):
    """stage y of a character's face centre (for close-up framing)."""
    return y + neck * s - up * s


DOOM_FACE = head_y(1490, 0.92)          # ~938
shots = []

# ---------------------------------------------------------------------------
# S1 HOOK (w0-11): wasteland of helmets. 3 beats: wide pull-out / helmet carpet insert / crush
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(12, -0.05)
dk = [K(0, "stand", "menace", x=540, y=1490, **DOOM_ST),
      K(w(5), "arms_crossed", "menace", dur=0.22),
      K(w(9), "crush_helmet", "menace", dur=0.10, ease="cubic")]
shots.append(Shot("s01_hook", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="storm"),
                  cams=beat_cams([(0, 1.62, 540, 1060, 0.66),            # hook pull-out 1.62 -> ~1.07
                                  (w(5), 2.0, 300, 1560, 1.05),           # insert: helmet carpet
                                  (w(9), 1.35, 560, 1180, 1.06)], t1),    # crush
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  overlays=[green_lightning(690, 1060, 860, 820, w(9), 0.75, seed=3)],
                  shakes=[(w(9, 0.04), 16)], trans_in=None))
D.sfx += [{"time": 0.05, "type": "thunder", "gain": 0.55}, {"time": w(9), "type": "thump", "gain": 0.9},
          {"time": w(9, 0.02), "type": "glass_crack", "gain": 0.35}]

# ---------------------------------------------------------------------------
# S2 UNMASK (w12-23): medium -> lifts mask (dissolve) -> extreme close-up reveal on "Tony"
# ---------------------------------------------------------------------------
t0, t1 = w(12, -0.05), w(24, -0.05)
dk = [K(t0, "stand", "menace", x=540, y=1490, **DOOM_ST),
      K(w(15), "unmask_hold", "sad", dur=0.22, ease="dissolve", mask_off=1.0, scar=1.0, shine=0.7),
      K(w(21), "unmask_hold", "teary", dur=0.3, mask_off=1.0, scar=1.0, shine=1.0)]
shots.append(Shot("s02_unmask", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="storm"),
                  cams=beat_cams([(t0, 1.45, 540, 1080), (w(19), 2.35, 540, DOOM_FACE + 20, 1.08)], t1),
                  actors=[ActorTrack(doom, dk, z=2, seed=3)], bg_blur=2.5,
                  overlays=[shock_ticks(540, DOOM_FACE - 150, w(21), 0.8, r=110)],
                  trans_in="dissolve", trans_dur=0.2))
D.sfx += [{"time": w(15), "type": "riser", "gain": 0.6}, {"time": w(21), "type": "boom", "gain": 0.8}]

# ---------------------------------------------------------------------------
# S3 MIRRORS (w24-34): whip in -> punch -> CRACK insert
# ---------------------------------------------------------------------------
T_PUNCH = w(28, 0.12)
t0, t1 = w(24, -0.05), w(35, -0.05)
dk = [K(t0, "stand", "menace", x=370, y=1490, **DOOM_ST, **look(0.35, 0.7)),
      K(w(26), "punch_wind", "menace", dur=0.16),
      K(T_PUNCH, "punch_mirror", "menace", dur=0.08, ease="cubic"),
      K(w(31), "drop_rain", "grief", dur=0.35, head_tilt=8, **look(0.3, 0.6))]
shots.append(Shot("s03a_mirror", t0, T_PUNCH, tod="night", set="doom_mirrors", set_kw=dict(cracked=False),
                  cams=beat_cams([(t0, 1.08, 540, 1120)], T_PUNCH, 1.08),
                  actors=[ActorTrack(doom, dk, z=2, seed=3)], trans_in="whip_lr", trans_dur=0.3))
shots.append(Shot("s03b_crack", T_PUNCH, t1, tod="night", set="doom_mirrors", set_kw=dict(cracked=True),
                  cams=beat_cams([(T_PUNCH, 1.3, 520, 1080), (w(32), 2.1, 545, 700, 1.06)], t1),
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  screen_fx=[callout("CRACK!", 760, 560, T_PUNCH, 0.9, 8)],
                  shakes=[(T_PUNCH, 22)], trans_in=None))
D.sfx += [{"time": T_PUNCH, "type": "glass_crack", "gain": 0.9}, {"time": T_PUNCH, "type": "thump", "gain": 0.7}]

# ---------------------------------------------------------------------------
# S4 HAPPY LAB FLASHBACK (w35-50): wide family -> wife -> son with wooden mask
# ---------------------------------------------------------------------------
T_BLAST = w(52, 0.05)
t0 = w(35, -0.05)
vk = [K(t0, "wave_happy", "happy", x=540, y=1480, **TONY_LAB),
      K(w(41), "stand", "joy_closed", dur=0.22, blush=0.3, **look(-0.3, -0.6)),
      K(w(46), "stand", "laugh", dur=0.2, **look(0.3, 0.6, 0.2)),
      K(w(51), "shock_blast", "shock", dur=0.12, ease="back")]
wfk = [K(t0, "hands_heart", "happy", x=275, y=1480, s=0.88, sit=0.0, **look(0.35, 0.7)),
       K(w(51), "shock", "shock", dur=0.12, ease="back")]
snk = [K(t0, "hold_mask", "happy", x=790, y=1475, s=1.05, sit=0.0, **look(-0.3, -0.6)),
       K(w(47), "cheer_mask", "laugh", dur=0.16, ease="back", wear_mask=1.0)]
shots.append(Shot("s04_happy_lab", t0, T_BLAST, tod="day", set="doom_throne", set_kw=dict(lab=True), flashback=0.5,
                  cams=beat_cams([(t0, 1.04, 540, 1140), (w(41), 1.7, 300, 1080), (w(45), 1.75, 770, 1180),
                                  (w(51), 1.1, 540, 1140)], T_BLAST),
                  actors=[ActorTrack(wife, wfk, z=1, seed=5), ActorTrack(tony, vk, z=2, seed=3),
                          ActorTrack(son, snk, z=3, seed=9)],
                  bg_layers=[sign_plate("VON DOOM LAB", 540, 140, w=300, h=56, size=32),
                             floor_litter((120, 1560, 960, 1880), n=8, seed=9, kind="toys")],
                  props=[(9, sparkle(800, 1120, w(47), 30))],
                  overlays=[warm_sun(0.24), light_shafts(380, 700, 220, 1500, 300, 0.14),
                            green_lightning(390, 740, 690, 990, w(51), 0.9, seed=7)],
                  trans_in="iris_portal", trans_dur=0.5))
D.sfx += [{"time": t0, "type": "sparkle", "gain": 0.35}, {"time": w(47), "type": "pop", "gain": 0.45},
          {"time": w(51), "type": "riser", "gain": 0.35}]

# ---------------------------------------------------------------------------
# S5 AFTERMATH (w52-65): zig-zag crack split -> grief -> scar close -> mask falls (insert) -> clutches it
# ---------------------------------------------------------------------------
t0, t1 = T_BLAST, w(66, -0.05)
T_DROP = w(62, -0.05)
T_PICK = w(64, 0.0)
VX, VY = 540, 1490
vk = [K(t0, "kneel_grief", "wail", x=VX, y=VY, s=0.92, sit=1.0, legs_hidden=False, outfit="lab", glasses=0.0,
        scar=1.0, tears=0.9, sob=0.7, prop_mid=None),
      K(w(58), None, "cry", dur=0.3, tears=1.0, sob=0.5, head_tilt=10),
      K(T_PICK, "kneel_grief", "cry", dur=0.2, ease="dissolve", tears=1.0, sob=0.4, prop_mid="wood_mask")]
shots.append(Shot("s05_aftermath", t0, t1, tod="night", set="doom_throne", set_kw=dict(lab=True),
                  cams=beat_cams([(t0, 1.1, 540, 1180), (w(58), 2.2, 540, head_y(VY, 0.92, -502, -10) + 30, 1.06),
                                  (w(62), 2.3, 700, 1470, 1.05), (T_PICK, 1.55, 560, 1160)], t1),
                  actors=[ActorTrack(tony, vk, z=2, seed=3)],
                  props=[(3, drop_bounce(lambda c: draw_wood_mask(c, 1.25), 700, 1280, 1525, T_DROP, 0.6,
                                         rot_from=-50, rot_to=12, t_end=T_PICK))],
                  bg_layers=[floor_litter((80, 1500, 1000, 1880), n=12, seed=3, kind="pebble", tod="night")],
                  overlays=[flash_boom(t0, 0.5, col=(1.0, 1.0, 1.0))],
                  trans_in="zigzag_split", trans_dur=0.5))
D.sfx += [{"time": t0, "type": "boom", "gain": 0.95}, {"time": w(58), "type": "heartbeat", "gain": 0.55},
          {"time": T_DROP + 0.36, "type": "thump", "gain": 0.6}]
# ---------------------------------------------------------------------------
# S6 PORTAL (w66-70): Doom tears open a portal (green energy into the ring) -> whip into the cabin
# ---------------------------------------------------------------------------
t0, t1 = w(66, -0.05), w(71, -0.05)
dk = [K(t0, "stand", "menace", x=300, y=1490, **DOOM_ST, **look(0.4, 0.8)),
      K(w(68), "cast_lightning", "menace", dur=0.14, ease="back", x=300)]
shots.append(Shot("s06_portal", t0, t1, tod="sunset", set="doom_throne", set_kw=dict(lab=True),
                  cams=beat_cams([(t0, 1.15, 460, 1120, 1.10)], t1),
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  overlays=[green_lightning(470, 900, 540, 865, w(68), 1.4, seed=11),
                            green_lightning(470, 940, 600, 900, w(68, 0.2), 1.2, seed=12)],
                  shakes=[(w(68), 10)], trans_in="tear_slide_lr"))
D.sfx += [{"time": w(68), "type": "riser", "gain": 0.5}, {"time": w(70), "type": "whoosh", "gain": 0.6}]

# ---------------------------------------------------------------------------
# S7 WARM CABIN (w71-79): close on Tony's (same) face -> pull wide -> daughter runs & hugs
# ---------------------------------------------------------------------------
t0, t1 = w(71, -0.05), w(80, -0.05)
tk = [K(t0, "stand", "smile", x=370, y=1480, **TONY_DAD, **look(0.35, 0.7)),
      K(w(74), "open_arms", "laugh", dur=0.18, ease="back", blush=0.4),
      K(w(78), "hug_kid", "joy_closed", dur=0.22, x=410, blush=0.55)]
mk = [K(t0, "stand", "happy", x=860, y=1480, **MORGAN_ST, **look(-0.4, -0.8)),
      K(w(75), "run_hug", "laugh", dur=1.0, gait="walk", ease="linear", x=545, walk_steps=5),
      K(w(78, 0.1), "hug_armor", "joy_closed", dur=0.18, x=530, blush=0.6)]
TONY_FACE = head_y(1480, 0.92, -502, 110)
shots.append(Shot("s07_cabin", t0, t1, tod="sunset", set="tony_cabin",
                  cams=beat_cams([(t0, 2.3, 370, TONY_FACE + 30, 1.05), (w(73), 1.08, 560, 1150, 1.05),
                                  (w(77), 1.5, 470, 1160, 1.06)], t1),
                  actors=[ActorTrack(tony, tk, z=2, seed=3), ActorTrack(morgan, mk, z=3, seed=7)],
                  props=[(4, sparkle(470, 1020, w(78), 30))],
                  overlays=[warm_sun(0.32), light_shafts(80, 330, 240, 1500, 420, 0.10, 3)],
                  bg_blur=0.0, trans_in="whip_lr", trans_dur=0.3))
D.sfx += [{"time": w(75) + 0.25 * k, "type": "step", "gain": 0.4} for k in range(4)]
D.sfx += [{"time": w(78), "type": "sparkle", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S8 RAIN WINDOW (w80-93): wide cold exterior -> reach -> warm window insert -> mask tear close-up
# ---------------------------------------------------------------------------
t0, t1 = w(80, -0.05), w(94, -0.05)
dk = [K(t0, "stand", "grief", x=315, y=1490, **DOOM_ST, **look(0.45, 0.85)),
      K(w(86), "reach_glass", "grief", dur=0.45, x=355, shine=1.0, **look(0.45, 0.85, -0.1)),
      K(w(92), "drop_rain", "mask_tear", dur=0.45, x=345, single_tear=0.9, **look(0.2, 0.4, 0.4))]
shots.append(Shot("s08_rain_window", t0, t1, tod="night", set="tony_cabin", set_kw=dict(outside_rain=True),
                  cams=beat_cams([(t0, 1.02, 540, 1120), (w(85), 1.45, 430, 1080), (w(89), 2.1, 760, 740, 1.05),
                                  (w(92), 2.25, 345, head_y(1490, 0.92) + 20, 1.06)], t1),
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  overlays=[rain_overlay(0.46)], trans_in="tear_slide_rl"))
D.sfx += [{"time": t0, "type": "thunder", "gain": 0.45}, {"time": w(89), "type": "sparkle", "gain": 0.25},
          {"time": w(92), "type": "heartbeat", "gain": 0.65}]

# ---------------------------------------------------------------------------
# S9 REFRAME (w94-108): kneels with photo -> photo insert -> memory polaroid of the stolen life
# ---------------------------------------------------------------------------
t0, t1 = w(94, -0.05), w(109, -0.05)
dk = [K(t0, "kneel_photo", "cry", x=540, y=1485, s=0.95, sit=1.0, legs_hidden=False, mask_off=1.0, scar=1.0,
        tears=0.85, sob=0.4),
      K(w(101), None, "wail", dur=0.35, tears=1.0, sob=0.75),
      K(w(105), None, "cry", dur=0.35, tears=1.0, sob=0.4)]


def family_memory(ctx, x, y, ww, hh, t):
    mini_scene(wife, "hands_heart", "happy", scale=0.34, dx=-110)(ctx, x, y, ww, hh, t)
    mini_scene(tony, "wave_happy", "happy", bg=None, scale=0.33, dx=10, outfit="lab", glasses=1.0)(ctx, x, y, ww, hh, t)
    mini_scene(son, "cheer_mask", "laugh", bg=None, scale=0.40, dx=130, wear_mask=1.0)(ctx, x, y, ww, hh, t)


shots.append(Shot("s09_reframe", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="crimson"),
                  cams=beat_cams([(t0, 1.08, 540, 1180), (w(99), 2.2, 540, 1220, 1.05), (w(103), 1.25, 540, 1150)],
                                 t1),
                  actors=[ActorTrack(doom, dk, z=2, seed=3)],
                  overlays=[polaroid_card(family_memory, 540, 560, w(103), t1 + 0.3, w=460, h=360, tilt=-5,
                                          caption="BEFORE THE IRON")],
                  bg_blur=0.0, trans_in="split", trans_dur=0.5))
D.sfx += [{"time": w(99), "type": "boom", "gain": 0.5}, {"time": w(103), "type": "paper_rustle", "gain": 0.6},
          {"time": w(103), "type": "sparkle", "gain": 0.3}]

# ---------------------------------------------------------------------------
# S10 TWIST (w109-127): kicks door -> sleepy girl -> hug -> "Daddy?" -> Doom's eyes
# ---------------------------------------------------------------------------
t0, t1 = w(109, -0.05), w(127, -0.05)
dk = [K(t0, "stand", "menace", x=960, y=1490, **DOOM_ST, **look(-0.45, -0.85)),
      K(w(113), "kick_door", "menace", dur=0.12, ease="cubic", x=760),
      K(w(117), "stand", "menace", dur=0.22, x=735, **look(-0.4, -0.8, 0.25)),
      K(w(122), "shock_freeze", "grief", dur=0.12, ease="back", x=735, eye_glow=0.0, shine=1.0,
        **look(-0.4, -0.8, 0.45))]
mk = [K(t0, "stand", "neutral", x=275, y=1485, **MORGAN_ST, eye_open=0.6, **look(0.4, 0.8)),
      K(w(120), "run_hug", "smile", dur=1.0, gait="walk", ease="linear", x=600, walk_steps=4, eye_open=0.75),
      K(w(122, 0.2), "hug_armor", "joy_closed", dur=0.18, x=612, blush=0.55, **look(0.4, 0.8, -0.35))]
MORGAN_FACE = head_y(1485, 1.02, -280, 70)
shots.append(Shot("s10_twist", t0, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
                  cams=beat_cams([(t0, 1.04, 640, 1160), (w(113), 1.25, 800, 1150, 1.0),
                                  (w(118), 2.0, 290, MORGAN_FACE + 60, 1.05), (w(122), 1.3, 640, 1180),
                                  (w(126), 2.35, 735, head_y(1490, 0.92) + 20, 1.06)], t1),
                  actors=[ActorTrack(doom, dk, z=2, seed=3),
                          ActorTrack(morgan, mk, z=3, seed=7, talk=[(w(126), we(126))])],
                  overlays=[rain_overlay(0.22), shock_ticks(735, head_y(1490, 0.92) - 140, w(126, 0.3), 0.9, r=105)],
                  screen_fx=[speech_bubble("Daddy?", 300, 560, w(126, -0.05), 1.4, tail=(60, 80))],
                  shakes=[(w(113), 18)], trans_in="tear_slide_lr"))
D.sfx += [{"time": w(113), "type": "thump", "gain": 0.9}, {"time": w(113, 0.05), "type": "door_creak", "gain": 0.6},
          {"time": w(120), "type": "step", "gain": 0.3}, {"time": w(120, 0.3), "type": "step", "gain": 0.3},
          {"time": w(126, 0.3), "type": "heartbeat", "gain": 0.7}]

# ---------------------------------------------------------------------------
# S11 PAYOFF (w127-end): froze -> kneels (dissolve) -> hands+mask insert -> walks into rain (doorframe parallax)
# ---------------------------------------------------------------------------
t0, t1 = w(127, -0.05), DUR + 0.1
T_HAND = w(135)
dk = [K(t0, "shock_freeze", "grief", x=735, y=1490, **DOOM_ST, shine=1.0, **look(-0.4, -0.8, 0.4)),
      K(w(129), "kneel_give_toy", "grief", dur=0.22, ease="dissolve", x=710, shine=1.0, **look(-0.4, -0.8, 0.2)),
      K(T_HAND, "kneel_empty", "mask_tear", dur=0.25, x=710, single_tear=0.5, **look(-0.4, -0.8)),
      K(w(138), "walk_away", "mask_tear", dur=1.45, gait="walk", ease="linear", x=960, walk_steps=4,
        single_tear=1.0, **look(0.3, 0.5))]
mk = [K(t0, "hug_armor", "smile", x=605, y=1485, **MORGAN_ST, blush=0.5, **look(0.4, 0.8, -0.2)),
      K(w(129), "stand", "surprised", dur=0.22, x=395, **look(0.4, 0.8)),
      K(T_HAND, "hold_wood_mask", "joy_closed", dur=0.22, ease="back", x=395, blush=0.7, **look(0.4, 0.8))]
shots.append(Shot("s11_payoff", t0, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
                  cams=beat_cams([(t0, 2.35, 735, head_y(1490, 0.92) + 20, 1.03), (w(129), 1.3, 560, 1190),
                                  (w(132), 2.1, 420, 1190, 1.05), (w(137), 1.15, 640, 1150, 1.45)], t1),
                  actors=[ActorTrack(morgan, mk, z=2, seed=7), ActorTrack(doom, dk, z=3, seed=3)],
                  props=[(4, sparkle(395, 1220, T_HAND, 30))],
                  overlays=[rain_overlay(0.26)],
                  fg_layers=[(1.3, fg_doorframe("right", x=835, tod="night", w=110, t_from=w(137)))],
                  trans_in=None))
D.sfx += [{"time": T_HAND, "type": "sparkle", "gain": 0.6}, {"time": w(138), "type": "door_creak", "gain": 0.35}]
D.sfx += [{"time": w(138) + 0.36 * k, "type": "step", "gain": 0.35} for k in range(4)]
D.sfx += [{"time": w(140), "type": "thunder", "gain": 0.35}]

D.shots = shots

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip", nargs=2, type=float, default=None)
    ap.add_argument("--out", default=os.path.join(EP_DIR, "out_v3"))
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.check:
        n = 30
        times = [min(DUR - 0.2, 0.3 + i * (DUR - 0.6) / (n - 1)) for i in range(n)]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=260))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, workers=a.workers, script_path=os.path.abspath(__file__))
