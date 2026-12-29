#!/usr/bin/env python3
"""
Episode 009 — v3 Clean Snappy Naman-Paced Re-Cut (audio_v3/ snappy 195 WPM Aiden VO -> out_v3/).

Upgrades driven by forensic comparison vs @iamnamang (_HCt6xQemTk, -LhBqMOrmoY, 1LMe8lTgAsM):
  * Clean v2 cel picture finish (NO embossed paper texture), brighter emerald/violet storm palettes
  * Snappy Aiden VO (52.1s, 169 words, ~195 WPM, 0 pauses >= 0.5s, jump-cut silence compression)
  * Smooth 30fps character animation + alive micro-motion + dynamic 30fps camera choreography
    (fast 1.78->1.04 hook pull-out, whip-zooms onto reveals, smooth tracking pans, zero frozen holds)
  * 15 distinct staged action beats (~1.8-2.8s/beat) with real physical motion: helmet crush,
    flash-masked unmasking + whip-zoom, mirror shatter + flying glass shards, happy lab + running son,
    ghostly fading family behind crying scarred Victor, spinning 30fps portal vortex, hard cut to warm
    cabin hug, walking in pouring rain, door kick + storm lightning, "Daddy?" whip-zoom, exit into rain
  * Crisp 0.26-0.30s tear/whip transitions + hard contrast cuts + diegetic foley (no caption rustle spam)
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import DoomSon, DoomWife, DrDoom, LatveriaChild, TonyVictor  # noqa: E402
from toon_director import Cam, Director, Shot, beat_cams  # noqa: E402
from toon_fx import (K, callout, drop_bounce, fg_doorframe, flash_boom, floor_litter,  # noqa: E402
                     glass_shards, green_lightning, light_shafts, look, mini_scene, polaroid_card,
                     portal_vortex, rain_overlay, reveal_flash, shock_ticks, sign_plate, sparkle,
                     speech_bubble, storm_lightning, warm_sun)
from toon_rig import ActorTrack  # noqa: E402
from cast.dr_doom import draw_wood_mask  # noqa: E402

D = Director(
    EP_DIR,
    hook_text="WHY DOOM HAD TONY'S FACE?",
    slug="why_doom_never_removed_his_mask_v3",
    look="v3",
    hook_tag="MARVEL HEADCANON",
    audio_dir="audio_v3",
)
w, we = D.w, D.we
DUR = D.duration

doom, tony, wife, son, morgan = DrDoom(), TonyVictor(), DoomWife(), DoomSon(), LatveriaChild()
DOOM_ST = dict(s=1.00, sit=0.0, legs_hidden=False, cloak_off=0.0)
TONY_LAB = dict(s=0.94, sit=0.0, legs_hidden=False, outfit="lab", glasses=1.0, scar=0.0)
TONY_DAD = dict(s=0.96, sit=0.0, legs_hidden=False, outfit="tony", glasses=0.0, scar=0.0)
MORGAN_ST = dict(s=1.04, sit=0.0, legs_hidden=False, outfit="morgan", doom_cloak=0.0)


def head_y(y, s, neck=-486, up=115):
    return y + neck * s - up * s


DOOM_FACE = head_y(1520, 1.00)
TONY_FACE = head_y(1490, 0.96, -502, 110)
shots = []

# ---------------------------------------------------------------------------
# S01 HOOK (w0-11, 0.00-3.78s): Luminous emerald wasteland, fast pull-out -> helmet pile -> crush!
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(12, -0.05)
dk = [
    K(0.0, "stand", "menace", x=540, y=1520, **DOOM_ST, **look(0.0, 0.0)),
    K(w(2), "arms_crossed", "menace", dur=0.22, ease="back", **look(0.18, 0.35)),
    K(w(7), "stand", "menace", dur=0.20, x=520, **look(-0.15, -0.30, 0.25)),
    K(w(9), "crush_helmet", "menace", dur=0.14, ease="cubic", x=540, **look(0.0, 0.0, 0.35)),
]
shots.append(Shot(
    "s01_hook", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="emerald"),
    cams=beat_cams([
        (0.0, 1.72, 540, 1000, 1.00, 540, 1170, "cubic"),     # clean Naman pull-out revealing castle + 22 helmets!
        (w(9), 1.04, 540, 1170, 1.48, 575, 1135, "whip"),     # energetic whip push straight into the helmet crush!
    ], t1),
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    bg_layers=[storm_lightning([0.15, w(9)], dur=0.22, seed=5)],
    overlays=[
        green_lightning(695, 1040, 860, 790, w(9), 0.70, seed=3),
        reveal_flash(w(9, 0.02), dur=0.20, col=(0.82, 1.0, 0.88), peak=0.45),
    ],
    shakes=[(w(9, 0.03), 18)],
    trans_in=None,
))
D.sfx += [
    {"time": 0.05, "type": "thunder", "gain": 0.55},
    {"time": w(9), "type": "thump", "gain": 0.90},
    {"time": w(9, 0.03), "type": "glass_crack", "gain": 0.35},
]

# ---------------------------------------------------------------------------
# S02 UNMASK REVEAL (w12-23, 3.78-7.25s): Violet storm -> flash mask rip -> FAST WHIP-ZOOM to Tony!
# ---------------------------------------------------------------------------
t0, t1 = w(12, -0.05), w(24, -0.05)
T_RIP = w(16, 0.0)
dk = [
    K(t0, "stand", "menace", x=540, y=1520, **DOOM_ST, **look(0.0, 0.0)),
    K(w(14), "punch_wind", "menace", dur=0.22, ease="inout", **look(-0.1, -0.2)),
    K(T_RIP, "unmask_hold", "sad", dur=0.14, ease="back", mask_off=1.0, scar=1.0, shine=0.85, **look(0.0, 0.0)),
    K(w(20), "unmask_hold", "teary", dur=0.28, mask_off=1.0, scar=1.0, shine=1.0, head_tilt=-4, **look(0.12, 0.25)),
    K(w(22), "unmask_hold", "grief", dur=0.26, mask_off=1.0, scar=1.0, shine=1.0, head_tilt=4, **look(-0.08, -0.15)),
]
shots.append(Shot(
    "s02_unmask", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="violet"),
    cams=[
        Cam(t0, 1.12, 540, 1150, "linear"),
        Cam(T_RIP, 1.38, 540, 1080, "inout"),
        Cam(w(19), 1.46, 540, 1050, "inout"),
        Cam(w(21, 0.15), 2.38, 540, DOOM_FACE + 10, "whip"),   # fast Naman whip-zoom right onto Tony's face!
        Cam(t1, 2.55, 540, DOOM_FACE + 4, "linear"),
    ],
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    bg_layers=[storm_lightning([t0 + 0.15, T_RIP - 0.08, w(22)], dur=0.22, seed=11)],
    overlays=[
        reveal_flash(T_RIP - 0.06, dur=0.28, col=(1.0, 1.0, 1.0), peak=0.92),
        shock_ticks(540, DOOM_FACE - 155, w(22), 0.75, r=112, col="#FFF6D6"),
    ],
    shakes=[(T_RIP, 12), (w(22), 10)],
    trans_in="tear_slide_lr", trans_dur=0.28,
))
D.sfx += [
    {"time": w(14), "type": "riser", "gain": 0.55},
    {"time": T_RIP, "type": "whoosh", "gain": 0.70},
    {"time": w(22), "type": "boom", "gain": 0.85},
]

# ---------------------------------------------------------------------------
# S03 HALL OF MIRRORS (w24-35, 7.25-10.65s): Whip in -> stride -> SHATTER mirror + glass shards!
# ---------------------------------------------------------------------------
t0, t1 = w(24, -0.05), w(36, -0.05)
T_SMASH = w(29, 0.08)
dk = [
    K(t0, "stand", "menace", x=255, y=1510, **DOOM_ST, **look(0.4, 0.8)),
    K(w(25), "stand", "menace", dur=0.55, gait="walk", ease="linear", x=375, walk_steps=2, **look(0.4, 0.8)),
    K(w(27), "punch_wind", "menace", dur=0.16, ease="back", x=375),
    K(T_SMASH, "punch_mirror", "menace", dur=0.08, ease="cubic", x=395),
    K(w(32), "drop_rain", "grief", dur=0.35, x=385, head_tilt=8, **look(0.35, 0.65)),
]
shots.append(Shot(
    "s03a_mirror", t0, T_SMASH, tod="night", set="doom_mirrors", set_kw=dict(cracked=False),
    cams=[Cam(t0, 1.06, 460, 1140, "linear"), Cam(T_SMASH, 1.28, 540, 1080, "cubic")],
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    trans_in="whip_lr", trans_dur=0.26,
))
shots.append(Shot(
    "s03b_crack", T_SMASH, t1, tod="night", set="doom_mirrors", set_kw=dict(cracked=True),
    cams=[
        Cam(T_SMASH, 1.26, 540, 1060, "linear"),
        Cam(w(31, 0.15), 2.08, 545, 720, "whip"),
        Cam(t1, 1.38, 490, 1120, "inout"),
    ],
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    overlays=[
        reveal_flash(T_SMASH, dur=0.20, col=(0.95, 0.98, 1.0), peak=0.72),
        glass_shards(550, 690, T_SMASH, dur=0.80, n=18, seed=9),
    ],
    screen_fx=[callout("CRACK!", 740, 560, T_SMASH, 0.85, 8)],
    shakes=[(T_SMASH, 24)],
    trans_in=None,
))
D.sfx += [
    {"time": T_SMASH, "type": "glass_crack", "gain": 0.95},
    {"time": T_SMASH, "type": "thump", "gain": 0.75},
]

# ---------------------------------------------------------------------------
# S04 HAPPY LAB (w36-47, 10.65-14.05s): Iris into sunny lab -> wife & Victor -> son dashes in!
# ---------------------------------------------------------------------------
t0, t1 = w(36, -0.05), w(48, -0.05)
vk = [
    K(t0, "wave_happy", "happy", x=510, y=1490, **TONY_LAB, **look(-0.3, -0.6)),
    K(w(41), "stand", "joy_closed", dur=0.22, ease="back", blush=0.35, **look(-0.35, -0.7)),
    K(w(45), "open_arms", "laugh", dur=0.22, ease="back", **look(0.35, 0.7, 0.15)),
]
wfk = [
    K(t0, "hands_heart", "happy", x=270, y=1490, s=0.92, sit=0.0, **look(0.35, 0.7)),
    K(w(42), "hands_heart", "joy_closed", dur=0.22, ease="back", blush=0.4, **look(0.38, 0.75)),
]
snk = [
    K(t0, "hold_mask", "happy", x=1060, y=1485, s=1.08, sit=0.0, **look(-0.35, -0.7)),
    K(w(43), "hold_mask", "laugh", dur=0.90, gait="walk", ease="linear", x=790, walk_steps=4),
    K(w(47), "cheer_mask", "laugh", dur=0.18, ease="back", x=790),
]
shots.append(Shot(
    "s04_happy_lab", t0, t1, tod="day", set="doom_throne", set_kw=dict(lab=True), flashback=0.35,
    cams=[
        Cam(t0, 1.46, 390, 1110, "linear"),
        Cam(w(43), 1.56, 430, 1100, "inout"),
        Cam(t1, 1.12, 575, 1150, "cubic"),                    # smooth pull-out & pan to catch running son!
    ],
    actors=[
        ActorTrack(wife, wfk, z=1, seed=5),
        ActorTrack(tony, vk, z=2, seed=3),
        ActorTrack(son, snk, z=3, seed=9),
    ],
    bg_layers=[
        sign_plate("VON DOOM LAB", 540, 150, w=320, h=58, size=32),
        floor_litter((120, 1560, 960, 1880), n=8, seed=9, kind="toys"),
    ],
    overlays=[warm_sun(0.28), light_shafts(360, 720, 220, 1500, 320, 0.16)],
    trans_in="iris_portal", trans_dur=0.38,
))
D.sfx += [
    {"time": t0 + 0.05, "type": "sparkle", "gain": 0.40},
    {"time": w(44), "type": "step", "gain": 0.30},
    {"time": w(44, 0.25), "type": "step", "gain": 0.30},
]

# ---------------------------------------------------------------------------
# S05 BOY WITH WOODEN MASK (w48-59, 14.05-17.60s): Close joyful beat — puts on wooden mask!
# ---------------------------------------------------------------------------
t0, t1 = w(48, -0.05), w(60, -0.05)
vk = [
    K(t0, "stand", "happy", x=450, y=1490, **TONY_LAB, **look(0.4, 0.8, 0.25)),
    K(w(55), "wave_happy", "laugh", dur=0.22, ease="back", blush=0.45, **look(0.45, 0.85, 0.2)),
    K(w(58), "stand", "joy_closed", dur=0.22, blush=0.55, **look(0.45, 0.85, 0.2)),
]
snk = [
    K(t0, "hold_mask", "happy", x=760, y=1485, s=1.10, sit=0.0, **look(-0.35, -0.7)),
    K(w(52), "cheer_mask", "laugh", dur=0.18, ease="back", x=730, wear_mask=1.0),
    K(w(57), "cheer_mask", "joy_closed", dur=0.20, ease="back", x=710, wear_mask=1.0, blush=0.5),
]
shots.append(Shot(
    "s05_wood_mask", t0, t1, tod="day", set="doom_throne", set_kw=dict(lab=True), flashback=0.32,
    cams=[
        Cam(t0, 1.58, 720, 1180, "linear"),
        Cam(w(55), 1.82, 690, 1170, "inout"),
        Cam(t1, 1.48, 595, 1140, "inout"),
    ],
    actors=[ActorTrack(tony, vk, z=2, seed=3), ActorTrack(son, snk, z=3, seed=9)],
    bg_layers=[floor_litter((120, 1560, 960, 1880), n=8, seed=9, kind="toys")],
    props=[(9, sparkle(730, 1100, w(52), 34)), (9, sparkle(600, 1020, w(57), 28))],
    overlays=[warm_sun(0.30), light_shafts(360, 720, 220, 1500, 320, 0.14)],
    trans_in=None,
))
D.sfx += [{"time": w(52), "type": "pop", "gain": 0.50}, {"time": w(57), "type": "sparkle", "gain": 0.40}]

# ---------------------------------------------------------------------------
# S06 LAB EXPLOSION (w60-70, 17.60-21.18s): Portal core overloads -> lightning -> BOOM!
# ---------------------------------------------------------------------------
t0, t1 = w(60, -0.05), w(71, -0.05)
vk = [
    K(t0, "stand", "surprised", x=540, y=1490, **TONY_LAB, **look(0.0, 0.0, -0.4)),
    K(w(63), "shock_blast", "shock", dur=0.14, ease="back", x=520),
    K(w(66), "shock_blast", "wail", dur=0.22, x=495, head_tilt=-8),
]
wfk = [
    K(t0, "stand", "surprised", x=280, y=1490, s=0.92, sit=0.0, **look(0.3, 0.6, -0.3)),
    K(w(63), "shock", "shock", dur=0.14, ease="back", x=240),
]
snk = [
    K(t0, "hold_mask", "surprised", x=790, y=1485, s=1.08, sit=0.0, wear_mask=1.0, **look(-0.3, -0.6, -0.3)),
    K(w(63), "hold_mask", "shock", dur=0.14, ease="back", x=835, wear_mask=0.0),
]
shots.append(Shot(
    "s06_blast", t0, t1, tod="day", set="doom_throne", set_kw=dict(lab=True), flashback=0.15,
    cams=[
        Cam(t0, 1.04, 540, 1140, "linear"),
        Cam(w(64), 1.32, 540, 1020, "cubic"),
        Cam(t1, 1.62, 540, 920, "whip"),
    ],
    actors=[
        ActorTrack(wife, wfk, z=1, seed=5),
        ActorTrack(tony, vk, z=2, seed=3),
        ActorTrack(son, snk, z=3, seed=9),
    ],
    overlays=[
        green_lightning(540, 865, 290, 980, w(62), 1.4, seed=7),
        green_lightning(540, 865, 800, 960, w(63), 1.4, seed=13),
        green_lightning(540, 865, 540, 1280, w(65), 1.2, seed=19),
        reveal_flash(w(68), dur=0.65, col=(0.88, 1.0, 0.90), peak=0.95),
    ],
    shakes=[(w(63), 16), (w(66), 24), (w(69), 28)],
    trans_in=None,
))
D.sfx += [
    {"time": w(61), "type": "riser", "gain": 0.60},
    {"time": w(63), "type": "thunder", "gain": 0.70},
    {"time": w(68), "type": "boom", "gain": 0.95},
]

# ---------------------------------------------------------------------------
# S07 GHOSTLY LOSS & FALLEN MASK (w71-83, 21.18-25.18s): Exact Naman 34-35s fading family ghosts!
# ---------------------------------------------------------------------------
t0, t1 = w(71, -0.05), w(84, -0.05)
T_DROP = w(80, -0.05)
T_PICK = w(82, 0.05)
VX, VY = 520, 1500
vk = [
    K(t0, "kneel_grief", "wail", x=VX, y=VY, s=0.96, sit=1.0, legs_hidden=False, outfit="lab",
      glasses=0.0, scar=1.0, tears=0.95, sob=0.8, prop_mid=None, **look(0.0, 0.0)),
    K(w(78), None, "cry", dur=0.25, tears=1.0, sob=0.6, head_tilt=10),
    K(T_PICK, "kneel_grief", "cry", dur=0.22, ease="dissolve", tears=1.0, sob=0.5, prop_mid="wood_mask"),
]
# Translucent ghostly wife & son fading away behind kneeling scarred Victor!
w_ghost = [
    K(t0, "hands_heart", "sad_smile", x=275, y=1440, s=0.90, sit=0.0, alpha=0.56, **look(0.3, 0.6)),
    K(w(73), "hands_heart", "sad_smile", dur=1.25, ease="inout", x=255, y=1395, alpha=0.0),
]
s_ghost = [
    K(t0, "hold_mask", "sad_smile", x=790, y=1450, s=1.02, sit=0.0, alpha=0.56, **look(-0.3, -0.6)),
    K(w(73), "hold_mask", "sad_smile", dur=1.25, ease="inout", x=810, y=1405, alpha=0.0),
]
shots.append(Shot(
    "s07_ghosts", t0, t1, tod="night", set="doom_throne", set_kw=dict(lab=True),
    cams=[
        Cam(t0, 1.06, 540, 1130, "linear"),
        Cam(w(77), 1.48, 520, 1110, "inout"),
        Cam(w(79, 0.15), 2.15, 520, head_y(VY, 0.96, -502, -10) + 12, "whip"),   # scar close-up!
        Cam(w(81), 2.05, 650, 1410, "cubic"),                                     # pan down to falling mask above caption!
        Cam(t1, 1.62, 560, 1180, "inout"),
    ],
    actors=[
        ActorTrack(wife, w_ghost, z=1, seed=5),
        ActorTrack(son, s_ghost, z=1, seed=9),
        ActorTrack(tony, vk, z=2, seed=3),
    ],
    props=[(3, drop_bounce(lambda c: draw_wood_mask(c, 1.32), 685, 1260, 1530, T_DROP, 0.50,
                           rot_from=-50, rot_to=14, t_end=T_PICK))],
    bg_layers=[floor_litter((80, 1500, 1000, 1880), n=14, seed=3, kind="pebble", tod="night")],
    overlays=[flash_boom(t0, 0.35, col=(1.0, 1.0, 1.0))],
    trans_in="zigzag_split", trans_dur=0.38,
))
D.sfx += [
    {"time": w(78), "type": "heartbeat", "gain": 0.60},
    {"time": T_DROP + 0.30, "type": "thump", "gain": 0.60},
]

# ---------------------------------------------------------------------------
# S08 SEALED IN IRON + SPINNING PORTAL (w84-95, 25.18-29.00s): Stride -> cast 30fps vortex -> zoom IN!
# ---------------------------------------------------------------------------
t0, t1 = w(84, -0.05), w(96, -0.02)
dk = [
    K(t0, "stand", "menace", x=220, y=1510, **DOOM_ST, **look(0.45, 0.85)),
    K(w(85), "stand", "menace", dur=0.95, gait="walk", ease="linear", x=330, walk_steps=3, **look(0.45, 0.85)),
    K(w(91), "cast_lightning", "menace", dur=0.18, ease="back", x=330),
]
shots.append(Shot(
    "s08_portal", t0, t1, tod="sunset", set="doom_throne", set_kw=dict(lab=True),
    cams=[
        Cam(t0, 1.12, 460, 1140, "linear"),
        Cam(w(92), 1.34, 520, 1090, "inout"),
        Cam(t1, 2.25, 690, 880, "whip"),                      # dive straight into the spinning portal!
    ],
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    bg_layers=[portal_vortex(690, 880, w(91, 0.1), dur=5.0, r_max=230)],
    overlays=[
        green_lightning(480, 910, 680, 870, w(91), 1.6, seed=11),
        green_lightning(480, 950, 720, 910, w(93), 1.4, seed=12),
    ],
    shakes=[(w(92), 14)],
    trans_in="whip_lr", trans_dur=0.26,
))
D.sfx += [
    {"time": w(86), "type": "step", "gain": 0.35},
    {"time": w(86, 0.3), "type": "step", "gain": 0.35},
    {"time": w(91), "type": "riser", "gain": 0.65},
    {"time": w(95), "type": "whoosh", "gain": 0.70},
]

# ---------------------------------------------------------------------------
# S09 WARM CABIN CONTRAST (w96-107, 29.00-32.68s): HARD CUT out of portal -> Tony close -> Morgan runs & hugs!
# ---------------------------------------------------------------------------
t0, t1 = w(96, -0.02), w(108, -0.05)
tk = [
    K(t0, "stand", "smile", x=365, y=1490, **TONY_DAD, **look(0.35, 0.7)),
    K(w(101), "open_arms", "laugh", dur=0.18, ease="back", blush=0.45),
    K(w(105), "hug_kid", "joy_closed", dur=0.22, ease="back", x=415, blush=0.60),
]
mk = [
    K(t0, "stand", "happy", x=910, y=1490, **MORGAN_ST, **look(-0.4, -0.8)),
    K(w(101), "run_hug", "laugh", dur=1.05, gait="walk", ease="linear", x=550, walk_steps=5),
    K(w(105, 0.1), "hug_armor", "joy_closed", dur=0.18, ease="back", x=535, blush=0.65),
]
shots.append(Shot(
    "s09_cabin", t0, t1, tod="sunset", set="tony_cabin",
    cams=[
        Cam(t0, 2.25, 365, TONY_FACE + 24, "linear"),         # instant face-match on Tony!
        Cam(w(101), 2.02, 375, TONY_FACE + 35, "inout"),
        Cam(w(103), 1.06, 560, 1160, "cubic"),                # fast pull-out revealing running daughter!
        Cam(t1, 1.54, 480, 1170, "inout"),                    # warm push onto the hug!
    ],
    actors=[ActorTrack(tony, tk, z=2, seed=3), ActorTrack(morgan, mk, z=3, seed=7)],
    props=[(4, sparkle(480, 1010, w(105), 34))],
    overlays=[warm_sun(0.34), light_shafts(80, 340, 240, 1500, 420, 0.12, 3)],
    trans_in=None,                                            # HARD CUT for max warm-vs-portal punch!
))
D.sfx += [{"time": w(101) + 0.22 * k, "type": "step", "gain": 0.35} for k in range(4)]
D.sfx += [{"time": w(105), "type": "sparkle", "gain": 0.50}]

# ---------------------------------------------------------------------------
# S10 RAINY WINDOW (w108-119, 32.68-36.70s): Doom walks in rain -> reaches warm glass -> mask tear whip-zoom!
# ---------------------------------------------------------------------------
t0, t1 = w(108, -0.05), w(120, -0.05)
dk = [
    K(t0, "stand", "grief", x=180, y=1510, **DOOM_ST, **look(0.45, 0.85)),
    K(w(109), "stand", "grief", dur=1.05, gait="walk", ease="linear", x=340, walk_steps=3, **look(0.45, 0.85)),
    K(w(113), "reach_glass", "grief", dur=0.45, ease="inout", x=365, shine=1.0, **look(0.45, 0.85, -0.1)),
    K(w(118), "drop_rain", "mask_tear", dur=0.32, x=350, single_tear=1.0, **look(0.2, 0.4, 0.4)),
]
shots.append(Shot(
    "s10_rain", t0, t1, tod="night", set="tony_cabin", set_kw=dict(outside_rain=True),
    cams=[
        Cam(t0, 1.04, 520, 1140, "linear"),
        Cam(w(113), 1.38, 460, 1080, "inout"),                # tracks Doom walking up to warm window
        Cam(w(117), 1.88, 630, 860, "inout"),                 # pushes into hand + glowing family inside
        Cam(w(119, 0.05), 2.30, 350, DOOM_FACE - 22, "whip"), # whip-zoom to single tear well above caption!
        Cam(t1, 2.42, 350, DOOM_FACE - 18, "linear"),
    ],
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    overlays=[rain_overlay(0.50, count=54)],
    trans_in="tear_slide_rl", trans_dur=0.28,
))
D.sfx += [
    {"time": t0, "type": "thunder", "gain": 0.45},
    {"time": w(110), "type": "step", "gain": 0.30},
    {"time": w(110, 0.32), "type": "step", "gain": 0.30},
    {"time": w(119), "type": "heartbeat", "gain": 0.70},
]

# ---------------------------------------------------------------------------
# S11 THE REFRAME (w120-131, 36.70-40.00s): Split to crimson wasteland + memory polaroid!
# ---------------------------------------------------------------------------
t0, t1 = w(120, -0.05), w(132, -0.05)
dk = [
    K(t0, "kneel_photo", "cry", x=540, y=1500, s=1.00, sit=1.0, legs_hidden=False, mask_off=1.0,
      scar=1.0, tears=0.9, sob=0.5),
    K(w(125), None, "wail", dur=0.28, tears=1.0, sob=0.8),
    K(w(129), None, "cry", dur=0.28, tears=1.0, sob=0.45),
]


def family_memory(ctx, x, y, ww, hh, t):
    mini_scene(wife, "hands_heart", "happy", scale=0.35, dx=-110)(ctx, x, y, ww, hh, t)
    mini_scene(tony, "wave_happy", "happy", bg=None, scale=0.34, dx=10, outfit="lab", glasses=1.0)(ctx, x, y, ww, hh, t)
    mini_scene(son, "cheer_mask", "laugh", bg=None, scale=0.41, dx=130, wear_mask=1.0)(ctx, x, y, ww, hh, t)


shots.append(Shot(
    "s11_reframe", t0, t1, tod="night", set="doom_wasteland", set_kw=dict(mood="crimson"),
    cams=[
        Cam(t0, 1.10, 540, 1200, "linear"),
        Cam(w(126), 1.85, 540, 1180, "cubic"),
        Cam(t1, 1.24, 540, 1120, "inout"),                    # pulls smoothly to reveal memory polaroid!
    ],
    actors=[ActorTrack(doom, dk, z=2, seed=3)],
    overlays=[polaroid_card(family_memory, 540, 560, w(127), t1 + 0.2, w=470, h=365, tilt=-5,
                            caption="BEFORE THE IRON")],
    trans_in="split", trans_dur=0.40,
))
D.sfx += [
    {"time": w(125), "type": "boom", "gain": 0.50},
    {"time": w(127), "type": "paper_rustle", "gain": 0.60},
    {"time": w(127), "type": "sparkle", "gain": 0.35},
]

# ---------------------------------------------------------------------------
# S12 STORMY DOOR KICK (w132-141, 40.00-43.92s): Tension -> BOOM kicks door wide open!
# ---------------------------------------------------------------------------
t0, t1 = w(132, -0.05), w(142, -0.05)
T_KICK = w(137, 0.02)
mk_pre = [K(t0, "stand", "neutral", x=370, y=1495, **MORGAN_ST, eye_open=0.55, **look(0.45, 0.85))]
shots.append(Shot(
    "s12a_before_kick", t0, T_KICK, tod="night", set="tony_cabin", set_kw=dict(door_open=False),
    cams=[Cam(t0, 1.04, 540, 1160, "linear"), Cam(T_KICK, 1.24, 620, 1130, "cubic")],
    actors=[ActorTrack(morgan, mk_pre, z=2, seed=7)],
    trans_in="whip_lr", trans_dur=0.26,
))
dk_kick = [
    K(T_KICK, "kick_door", "menace", x=870, y=1510, **DOOM_ST, **look(-0.45, -0.85)),
    K(w(139), "stand", "menace", dur=0.35, ease="cubic", x=745, **look(-0.45, -0.85, 0.2)),
]
mk_kick = [
    K(T_KICK, "flinch", "surprised", x=350, y=1495, **MORGAN_ST, **look(0.45, 0.85)),
    K(w(139), "stand", "neutral", dur=0.25, x=355, eye_open=0.65, **look(0.45, 0.85)),
]
shots.append(Shot(
    "s12b_kick", T_KICK, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
    cams=[
        Cam(T_KICK, 1.32, 740, 1140, "linear"),
        Cam(w(139), 1.06, 560, 1160, "cubic"),
        Cam(t1, 1.24, 590, 1160, "inout"),
    ],
    actors=[ActorTrack(doom, dk_kick, z=2, seed=3), ActorTrack(morgan, mk_kick, z=3, seed=7)],
    overlays=[
        rain_overlay(0.28),
        reveal_flash(T_KICK, dur=0.22, col=(0.90, 0.96, 1.0), peak=0.68),
    ],
    shakes=[(T_KICK, 24)],
    trans_in=None,
))
D.sfx += [
    {"time": t0 + 0.1, "type": "thunder", "gain": 0.45},
    {"time": T_KICK, "type": "thump", "gain": 0.95},
    {"time": T_KICK + 0.04, "type": "door_creak", "gain": 0.65},
]

# ---------------------------------------------------------------------------
# S13 "DADDY?" TWIST (w142-154, 43.92-47.55s): Doom raises hand -> Morgan hugs armor -> WHIP-ZOOM!
# ---------------------------------------------------------------------------
t0, t1 = w(142, -0.05), w(155, -0.05)
dk = [
    K(t0, "cast_lightning", "menace", x=745, y=1510, **DOOM_ST, **look(-0.45, -0.85, 0.2)),
    K(w(150), "shock_freeze", "grief", dur=0.14, ease="back", x=745, eye_glow=0.0, shine=1.0,
      **look(-0.4, -0.8, 0.45)),
]
mk = [
    K(t0, "stand", "neutral", x=355, y=1495, **MORGAN_ST, eye_open=0.65, **look(0.45, 0.85)),
    K(w(146), "run_hug", "smile", dur=0.92, gait="walk", ease="linear", x=605, walk_steps=4, eye_open=0.80),
    K(w(150), "hug_armor", "joy_closed", dur=0.16, ease="back", x=618, blush=0.60, **look(0.4, 0.8, -0.35)),
]
shots.append(Shot(
    "s13_daddy", t0, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
    cams=[
        Cam(t0, 1.28, 620, 1140, "linear"),
        Cam(w(146), 1.38, 560, 1160, "inout"),                # tracks Morgan crossing to Doom
        Cam(w(153, 0.35), 1.34, 620, 1150, "inout"),          # holds clean two-shot for "Daddy?" bubble!
        Cam(w(154, 0.25), 2.40, 745, DOOM_FACE - 12, "whip"), # FAST WHIP-ZOOM onto Doom's eyes!
        Cam(t1, 2.52, 745, DOOM_FACE - 14, "linear"),
    ],
    actors=[
        ActorTrack(doom, dk, z=2, seed=3),
        ActorTrack(morgan, mk, z=3, seed=7, talk=[(w(154), we(154))]),
    ],
    overlays=[
        rain_overlay(0.24),
        shock_ticks(745, DOOM_FACE - 150, w(154, 0.12), 0.85, r=110, col="#FFF6D6"),
    ],
    screen_fx=[speech_bubble("Daddy?", 340, 880, w(152, 0.15), 0.65, tail=(95, 110))],
    trans_in=None,
))
D.sfx += [
    {"time": w(146), "type": "step", "gain": 0.30},
    {"time": w(146, 0.28), "type": "step", "gain": 0.30},
    {"time": w(154, 0.06), "type": "heartbeat", "gain": 0.80},
]

# ---------------------------------------------------------------------------
# S14 PAYOFF & EXIT (w155-end, 47.55-52.12s): Kneels -> hands wooden mask -> walks out into rain!
# ---------------------------------------------------------------------------
t0, t1 = w(155, -0.05), DUR + 0.08
T_HAND = w(161)
dk = [
    K(t0, "shock_freeze", "grief", x=745, y=1510, **DOOM_ST, eye_glow=0.0, shine=1.0, **look(-0.4, -0.8, 0.4)),
    K(w(157), "kneel_give_toy", "grief", dur=0.26, ease="dissolve", x=715, eye_glow=0.0, shine=1.0,
      **look(-0.4, -0.8, 0.2)),
    K(T_HAND, "kneel_empty", "mask_tear", dur=0.22, x=715, single_tear=0.7, **look(-0.4, -0.8)),
    K(w(165), "walk_away", "mask_tear", dur=1.40, gait="walk", ease="linear", x=1040, walk_steps=4,
      single_tear=1.0, **look(0.35, 0.6)),
]
mk = [
    K(t0, "hug_armor", "smile", x=618, y=1495, **MORGAN_ST, blush=0.5, **look(0.4, 0.8, -0.2)),
    K(w(155, 0.15), "stand", "surprised", dur=0.45, ease="inout", x=415, **look(0.4, 0.8)),
    K(T_HAND, "hold_wood_mask", "joy_closed", dur=0.22, ease="back", x=415, blush=0.75, **look(0.4, 0.8)),
]
shots.append(Shot(
    "s14_payoff", t0, t1, tod="night", set="tony_cabin", set_kw=dict(door_open=True),
    cams=[
        Cam(t0, 2.45, 745, DOOM_FACE - 14, "linear"),
        Cam(w(157, 0.2), 1.30, 560, 1180, "cubic"),           # pulls smoothly back to two-shot kneel!
        Cam(w(163), 1.82, 465, 1185, "inout"),                # warm close on mask in Morgan's hands!
        Cam(w(166), 1.12, 650, 1160, "cubic"),                # pulls back to frame doorway exit
        Cam(t1, 1.36, 780, 1150, "inout"),                    # tracks Doom walking back into the rain
    ],
    actors=[ActorTrack(morgan, mk, z=2, seed=7), ActorTrack(doom, dk, z=3, seed=3)],
    props=[(4, sparkle(405, 1220, T_HAND, 34))],
    overlays=[rain_overlay(0.32)],
    fg_layers=[(1.3, fg_doorframe("right", x=855, tod="night", w=110, t_from=w(165)))],
    trans_in=None,
))
D.sfx += [
    {"time": T_HAND, "type": "sparkle", "gain": 0.65},
    {"time": w(165), "type": "door_creak", "gain": 0.40},
    {"time": w(165, 0.25), "type": "step", "gain": 0.35},
    {"time": w(165, 0.60), "type": "step", "gain": 0.35},
    {"time": w(165, 0.95), "type": "step", "gain": 0.35},
    {"time": w(167), "type": "thunder", "gain": 0.35},
]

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
        times = [min(DUR - 0.15, 0.25 + i * (DUR - 0.5) / (n - 1)) for i in range(n)]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=260))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, workers=a.workers, script_path=os.path.abspath(__file__))
