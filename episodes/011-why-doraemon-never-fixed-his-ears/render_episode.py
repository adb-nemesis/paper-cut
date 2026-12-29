#!/usr/bin/env python3
"""
Episode 011 — "Why Doraemon Never Fixed His Missing Ears" (v3.1 clean snappy 30fps pipeline).

Run:
    ./bin/render.sh episodes/011-why-doraemon-never-fixed-his-ears/render_episode.py --check
    ./bin/render.sh episodes/011-why-doraemon-never-fixed-his-ears/render_episode.py --strip 27 31
    ./bin/render.sh episodes/011-why-doraemon-never-fixed-his-ears/render_episode.py --workers 4
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

import sets_doraemon_park  # noqa: E402, F401  (registers "dora_park")
from toon_cast import PROPS  # noqa: E402, F401  (must import before cast.*)
from cast.doraemon_extras import BullyKid, DoraemonEp11, NobitaEp11  # noqa: E402
from toon_director import Cam, Director, Shot  # noqa: E402
from toon_fx import (K, ambient_dust, anger_vein, citation_tag, crumbs, exclaim, floor_litter,  # noqa: E402
                     light_shafts, look, rain_overlay, reveal_flash, shock_ticks, sparkle,
                     speech_bubble, storm_lightning, tv_glow, warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(
    EP_DIR,
    hook_text="WHY DORAEMON KEPT NO EARS?",
    slug="why_doraemon_never_fixed_his_ears",
    look="v3",
    hook_tag="DORAEMON HEADCANON",
)
w, we = D.w, D.we
DUR = D.duration

dora = DoraemonEp11()
nobi = NobitaEp11()
bully = BullyKid()

DORA_ST = dict(s=1.02, sit=0.0, legs_hidden=False, yellow_ears=0.0, yellow_body=0.0)
NOBI_ST = dict(s=0.96, sit=0.0, legs_hidden=False, paper_ears=0.0)
BULLY_ST = dict(s=0.94, sit=0.0, legs_hidden=False)

shots = []

# ---------------------------------------------------------------------------
# S01 HOOK (w0-12, 0.00-3.54s): Bright room, fast 1.72->1.00 pull-out, Time TV + gadgets!
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(13, -0.04)
dk = [
    K(0.0, "stand", "happy", x=540, y=1520, **DORA_ST, **look(0.0, 0.0)),
    K(w(3), "hold_tv", "awe", dur=0.18, ease="back", x=540, y=1520, **look(0.0, 0.0, 0.2)),
    K(w(6), "cheer", "laugh", dur=0.18, ease="back", x=540, y=1520, prop_mid=None, shine=1.0,
      **look(0.0, 0.0)),
    K(w(9), "hands_chest", "happy", dur=0.20, ease="back", x=540, y=1520, shine=1.0, blush=0.25,
      head_tilt=-5, **look(0.05, 0.15)),
]
shots.append(Shot(
    "s01_hook", t0, t1, tod="day", set="room",
    cams=[
        Cam(0.0, 1.72, 540, 1110, "linear"),
        Cam(w(5), 1.18, 540, 1195, "cubic"),                  # fast Naman hook pull-out keeping Time TV clear of caption!
        Cam(w(9), 1.12, 540, 1175, "inout"),
        Cam(t1, 1.22, 540, 1150, "inout"),
    ],
    actors=[ActorTrack(dora, dk, z=2, seed=3)],
    bg_layers=[floor_litter((100, 1480, 980, 1840), n=8, seed=7, kind="toys", tod="day")],
    props=[
        (6, sparkle(350, 1060, w(6), 34)),
        (6, sparkle(740, 1040, w(6, 0.12), 30)),
        (6, sparkle(540, 960, w(9), 34)),
    ],
    overlays=[
        warm_sun(0.24),
        light_shafts(330, 790, 300, 1500, 340, 0.13),
        tv_glow(lambda _t: (540, 1300), w(3), strength=0.26),
    ],
    trans_in=None,
))
D.sfx += [
    {"time": w(3), "type": "pop", "gain": 0.50},
    {"time": w(6), "type": "sparkle", "gain": 0.45},
    {"time": w(9), "type": "sparkle", "gain": 0.40},
]

# ---------------------------------------------------------------------------
# S02 MYSTERY (w13-23, 3.54-6.60s): Factory yellow Doraemon loses ears -> earless whip-zoom!
# ---------------------------------------------------------------------------
t0, t_cut, t1 = w(13, -0.04), w(20, -0.04), w(24, -0.04)
dk_flash = [
    K(t0, "stand", "happy", x=540, y=1520, s=1.04, sit=0.0, legs_hidden=False,
      yellow_body=1.0, yellow_ears=1.0, **look(0.0, 0.0)),
    K(w(15), "stand", "shock", dur=0.14, ease="back", x=540, y=1520,
      arm_l_tgt=(-158, -325), arm_r_tgt=(158, -325), yellow_body=1.0, yellow_ears=1.0),
    K(w(16, 0.06), "wipe_tears", "wail", dur=0.12, ease="cubic", x=540, y=1520,
      yellow_body=0.0, yellow_ears=0.0, tears=1.0, sob=0.85),
]
shots.append(Shot(
    "s02a_yellow_flash", t0, t_cut, tod="sunset", set="room", flashback=0.35,
    cams=[
        Cam(t0, 1.24, 540, 1080, "linear"),
        Cam(w(15), 1.48, 540, 1045, "cubic"),
        Cam(t_cut, 1.68, 540, 1030, "whip"),
    ],
    actors=[ActorTrack(dora, dk_flash, z=2, seed=4)],
    overlays=[
        warm_sun(0.24),
        shock_ticks(540, 865, w(15), 0.55, r=112, col="#E6312B"),
        reveal_flash(w(16, 0.02), dur=0.24, col=(1.0, 0.96, 0.86), peak=0.86),
        crumbs(420, 920, w(16, 0.05), dur=0.65, n=10, seed=5, col="#F8CC2E"),
        crumbs(660, 920, w(16, 0.05), dur=0.65, n=10, seed=8, col="#F8CC2E"),
    ],
    shakes=[(w(16, 0.04), 20)],
    trans_in="tear_slide_lr", trans_dur=0.28,
))

dk_earless = [
    K(t_cut, "sit", "sad", x=540, y=1545, **DORA_ST, head_tilt=-6, **look(-0.15, -0.35, 0.35)),
    K(w(22), "sit", "teary", dur=0.24, x=540, y=1545, head_tilt=-8, shine=1.0,
      **look(-0.10, -0.20, 0.30)),
]
shots.append(Shot(
    "s02b_earless", t_cut, t1, tod="sunset", set="room",
    cams=[
        Cam(t_cut, 1.16, 540, 1140, "linear"),
        Cam(w(22, 0.08), 1.88, 540, 1125, "whip"),            # crisp whip-zoom onto smooth earless blue head!
        Cam(t1, 1.98, 540, 1118, "linear"),
    ],
    actors=[ActorTrack(dora, dk_earless, z=2, seed=4)],
    overlays=[warm_sun(0.24)],
    trans_in=None,
))
D.sfx += [
    {"time": w(15), "type": "pop", "gain": 0.45},
    {"time": w(16, 0.04), "type": "thump", "gain": 0.85},
    {"time": w(20), "type": "whoosh", "gain": 0.60},
    {"time": w(22), "type": "heartbeat", "gain": 0.65},
]

# ---------------------------------------------------------------------------
# S03 QUESTION (w24-34, 6.60-9.40s): Why didn't a genius robot fix his own head?
# ---------------------------------------------------------------------------
t0, t1 = w(24, -0.04), w(35, -0.04)
dk = [
    K(t0, "stand", "surprised", x=540, y=1520, **DORA_ST, **look(0.0, 0.0)),
    K(w(28), "reach_pocket", "smile", dur=0.20, ease="back", x=540, y=1520, head_tilt=-5,
      **look(0.15, 0.35, 0.25)),
    K(w(31), "stand", "nervous", dur=0.18, ease="back", x=540, y=1520,
      arm_l_tgt=(-152, -335), arm_r_tgt=(152, -335), head_tilt=7, sweat=1.0, **look(0.0, 0.0, -0.25)),
]
shots.append(Shot(
    "s03_question", t0, t1, tod="day", set="room",
    cams=[
        Cam(t0, 1.24, 540, 1110, "linear"),
        Cam(w(28), 1.50, 540, 1175, "inout"),
        Cam(w(31, 0.12), 1.84, 540, 1065, "whip"),            # whip up to his smooth round earless head!
        Cam(t1, 1.92, 540, 1055, "linear"),
    ],
    actors=[ActorTrack(dora, dk, z=2, seed=5)],
    overlays=[
        warm_sun(0.22),
        light_shafts(330, 790, 300, 1500, 340, 0.12),
        exclaim(745, 980, w(24, 0.055), 0.72, 1.05),
        anger_vein(360, 965, w(31, 0.005), 0.85, 0.9),
    ],
    trans_in="whip_lr", trans_dur=0.26,
))
D.sfx += [
    {"time": w(24), "type": "pop", "gain": 0.50},
    {"time": w(28), "type": "whoosh", "gain": 0.45},
    {"time": w(31), "type": "pop", "gain": 0.45},
]

# ---------------------------------------------------------------------------
# S04 PILL REVEAL (w35-47, 9.40-13.92s): Day one -> pulls out glowing Restore Pill!
# ---------------------------------------------------------------------------
t0, t1 = w(35, -0.04), w(48, -0.04)
dk = [
    K(t0, "hands_chest", "smile", x=485, y=1520, **DORA_ST, lean=4, **look(0.10, 0.25)),
    K(w(39), "reach_pocket", "happy", dur=0.20, ease="back", x=485, y=1520, lean=0,
      **look(0.20, 0.45, 0.35)),
    K(w(43), "hold_pill", "awe", dur=0.18, ease="back", x=485, y=1520, shine=1.0,
      **look(0.26, 0.60, 0.05)),
]
shots.append(Shot(
    "s04_pill", t0, t1, tod="day", set="room",
    cams=[
        Cam(t0, 1.12, 515, 1140, "linear"),
        Cam(w(39), 1.32, 510, 1150, "inout"),
        Cam(w(46, 0.05), 1.66, 565, 1120, "whip"),            # whip-zoom onto Doraemon + glowing Restore Pill!
        Cam(t1, 1.74, 570, 1112, "linear"),
    ],
    actors=[ActorTrack(dora, dk, z=2, seed=6)],
    props=[
        (6, sparkle(685, 1170, w(45), 34, col=(1.0, 0.94, 0.62))),
        (6, sparkle(720, 1245, w(46, 0.15), 28, col=(1.0, 0.72, 0.88))),
    ],
    overlays=[
        warm_sun(0.26),
        ambient_dust(14, seed=4, strength=0.45),
        tv_glow(lambda _t: (690, 1195), w(43), strength=0.55, col=(1.0, 0.80, 0.90)),
        reveal_flash(w(46), dur=0.22, col=(1.0, 0.94, 0.82), peak=0.52),
    ],
    trans_in="tear_slide_rl", trans_dur=0.28,
))
D.sfx += [
    {"time": w(39), "type": "pop", "gain": 0.45},
    {"time": w(42), "type": "riser", "gain": 0.50},
    {"time": w(46), "type": "sparkle", "gain": 0.65},
    {"time": w(46, 0.04), "type": "pop", "gain": 0.50},
]

# ---------------------------------------------------------------------------
# S05 GLOW VISION (w48-59, 13.92-17.02s): Imagination beat — bright yellow ears pop on!
# ---------------------------------------------------------------------------
t0, t1 = w(48, -0.04), w(60, -0.04)
dk = [
    K(t0, "hold_pill", "awe", x=485, y=1520, **DORA_ST, shine=1.0, **look(0.26, 0.60, 0.05)),
    K(w(49), "hold_pill", "happy", dur=0.20, x=505, y=1520, arm_r_tgt=(145, -310),
      **look(0.18, 0.40, -0.05)),
    K(w(53, 0.05), "hold_pill", "laugh", dur=0.22, ease="back", x=520, y=1520,
      yellow_ears=1.0, blush=0.45, shine=1.0, head_tilt=-4, **look(0.0, 0.0)),
    K(w(57), "cheer", "joy_closed", dur=0.20, ease="back", x=520, y=1520,
      yellow_ears=1.0, blush=0.55, head_tilt=4, **look(0.0, 0.0)),
]
shots.append(Shot(
    "s05_glow", t0, t1, tod="day", set="room",
    cams=[
        Cam(t0, 1.72, 565, 1112, "linear"),
        Cam(w(53), 1.62, 520, 1065, "inout"),
        Cam(w(54, 0.14), 1.84, 520, 1020, "whip"),            # bright whip-push onto glowing yellow ears!
        Cam(t1, 1.92, 520, 1010, "linear"),
    ],
    actors=[ActorTrack(dora, dk, z=2, seed=6)],
    props=[
        (6, sparkle(345, 920, w(53, 0.05), 36, col=(1.0, 0.94, 0.50))),
        (6, sparkle(700, 925, w(53, 0.18), 34, col=(1.0, 0.94, 0.50))),
        (6, sparkle(525, 860, w(57), 32, col=(1.0, 0.96, 0.65))),
    ],
    overlays=[
        warm_sun(0.36, center=(520, 960)),
        light_shafts(330, 790, 300, 1500, 340, 0.20),
        reveal_flash(w(53, 0.02), dur=0.26, col=(1.0, 0.96, 0.72), peak=0.78),
    ],
    trans_in=None,
))
D.sfx += [
    {"time": w(53), "type": "sparkle", "gain": 0.70},
    {"time": w(55), "type": "pop", "gain": 0.50},
    {"time": w(57), "type": "sparkle", "gain": 0.50},
]

# ---------------------------------------------------------------------------
# S06 LOOK OUTSIDE -> RAINY AKICHI PARK (w60-72, 17.02-20.60s)
# ---------------------------------------------------------------------------
t0, t_park, t1 = w(60, -0.04), w(65, -0.04), w(73, -0.04)
dk_peek = [
    K(t0, "peek_window", "surprised", x=560, y=1520, **DORA_ST, **look(-0.55, -0.80, 0.15)),
    K(w(63), "peek_window", "sad", dur=0.26, x=520, y=1520, head_tilt=-6,
      **look(-0.60, -0.85, 0.28)),
]
shots.append(Shot(
    "s06a_peek", t0, t_park, tod="day", set="room",
    cams=[
        Cam(t0, 1.20, 520, 1110, "linear"),
        Cam(t_park, 1.56, 465, 1085, "cubic"),
    ],
    actors=[ActorTrack(dora, dk_peek, z=2, seed=7)],
    trans_in=None,
))

nk_rain = [
    K(t_park, "slump", "cry", x=535, y=1560, s=0.90, sit=0.0, legs_hidden=False, paper_ears=0.0,
      tears=1.0, sob=0.65, head_tilt=-9, **look(0.0, 0.0, 0.45)),
    K(w(69), "wipe_tears", "cry", dur=0.35, x=535, y=1560, tears=1.0, sob=0.70, head_tilt=-10),
]
shots.append(Shot(
    "s06b_rain_park", t_park, t1, tod="night", set="dora_park", set_kw=dict(rain=True),
    cams=[
        Cam(t_park, 1.00, 540, 1140, "linear"),               # full iconic Akichi pipes + pouring rain!
        Cam(t1, 1.46, 535, 1125, "inout"),                    # tender push-in on crying Nobita alone
    ],
    actors=[ActorTrack(nobi, nk_rain, z=2, seed=9)],
    bg_layers=[storm_lightning([t_park + 0.08], dur=0.22, seed=11)],
    overlays=[rain_overlay(0.54, count=58)],
    trans_in=None,                                            # hard contrast cut straight into rain!
))
D.sfx += [
    {"time": w(60), "type": "whoosh", "gain": 0.45},
    {"time": t_park, "type": "thunder", "gain": 0.60},
]

# ---------------------------------------------------------------------------
# S07 TEASED IN RAIN (w73-84, 20.60-24.00s): Two bullies laughing & waving zero_test!
# ---------------------------------------------------------------------------
t0, t1 = w(73, -0.04), w(85, -0.04)
nk_teased = [
    K(t0, "slump", "cry", x=530, y=1565, s=0.88, sit=0.0, legs_hidden=False, paper_ears=0.0,
      tears=1.0, sob=0.60, head_tilt=-10, **look(0.0, 0.0, 0.45)),
    K(w(77), "slump", "wail", dur=0.22, x=525, y=1565, head_tilt=-13, tears=1.0, sob=0.80),
    K(w(81), "wipe_tears", "cry", dur=0.25, x=525, y=1565, tears=1.0, sob=0.70, head_tilt=-11),
]
b1k = [
    K(t0, "point_laugh", "mock_laugh", x=812, y=1545, **BULLY_ST, variant="orange",
      **look(-0.35, -0.70)),
    K(w(74, 0.25), "point_laugh", "mock_laugh", dur=0.14, x=812, y=1545, bob=-10, head_tilt=12),
    K(w(76), "point_laugh", "mock_laugh", dur=0.16, x=812, y=1545, bob=0, head_tilt=6),
    K(w(80), "wave_test", "mock_laugh", dur=0.14, ease="back", x=798, y=1545, prop_r_rot=18,
      **look(-0.35, -0.70)),
    K(w(82), "wave_test", "mock_laugh", dur=0.16, x=798, y=1545, prop_r_rot=-10, bob=-8),
    K(w(83, 0.15), "wave_test", "mock_laugh", dur=0.16, x=798, y=1545, prop_r_rot=16, bob=0),
]
b2k = [
    K(t0, "point_laugh", "laugh", x=195, y=1538, s=0.88, sit=0.0, legs_hidden=False,
      variant="teal", flip=True, **look(0.35, 0.70)),
    K(w(75), "point_laugh", "mock_laugh", dur=0.16, x=204, y=1538, bob=-10, head_tilt=12),
    K(w(78), "point_laugh", "laugh", dur=0.18, x=195, y=1538, bob=0, head_tilt=6),
    K(w(81), "point_laugh", "mock_laugh", dur=0.16, x=204, y=1538, bob=-8, head_tilt=11),
]
shots.append(Shot(
    "s07_teased", t0, t1, tod="night", set="dora_park", set_kw=dict(rain=True),
    cams=[
        Cam(t0, 1.02, 540, 1140, "linear"),                   # wide 3-shot: Nobita surrounded by BOTH bullies!
        Cam(w(77), 1.24, 545, 1120, "inout"),
        Cam(w(81, 0.05), 1.50, 745, 1020, "whip"),            # whip onto bully waving giant red '0' test paper!
        Cam(t1, 1.58, 755, 1015, "linear"),
    ],
    actors=[
        ActorTrack(bully, b2k, z=1, seed=12),
        ActorTrack(nobi, nk_teased, z=2, seed=9),
        ActorTrack(bully, b1k, z=3, seed=14),
    ],
    overlays=[rain_overlay(0.50, count=52)],
    trans_in="whip_lr", trans_dur=0.24,
))
D.sfx += [
    {"time": w(74), "type": "pop", "gain": 0.45},
    {"time": w(80), "type": "whoosh", "gain": 0.55},
    {"time": w(82), "type": "paper_rustle", "gain": 0.55},
]

# ---------------------------------------------------------------------------
# S08 WHISPER (w85-96, 24.00-27.34s): Nobita wipes tears -> "Only broken one?"
# ---------------------------------------------------------------------------
t0, t1 = w(85, -0.04), w(97, -0.04)
nk_whisp = [
    K(t0, "wipe_tears", "cry", x=530, y=1560, **NOBI_ST, tears=1.0, sob=0.65, head_tilt=-8,
      **look(0.0, 0.0, 0.35)),
    K(w(86, 0.15), "wipe_tears", "cry", dur=0.18, x=530, y=1560, arm_r_tgt=(44, -552)),
    K(w(87, 0.15), "wipe_tears", "cry", dur=0.18, x=530, y=1560, arm_r_tgt=(28, -532)),
    K(w(89), "slump", "teary", dur=0.28, x=530, y=1560, tears=0.65, shine=1.0, sob=0.35,
      head_tilt=-10, **look(0.0, 0.0, 0.50)),
]
shots.append(Shot(
    "s08_whisper", t0, t1, tod="night", set="dora_park", set_kw=dict(rain=True),
    cams=[
        Cam(t0, 1.38, 530, 1105, "linear"),
        Cam(w(89), 1.62, 530, 1055, "inout"),
        Cam(t1, 1.78, 530, 1030, "inout"),                    # smooth hold-push so speech bubble never collides!
    ],
    actors=[ActorTrack(nobi, nk_whisp, z=2, seed=9, talk=[(w(90), we(96))])],
    overlays=[rain_overlay(0.52, count=54)],
    screen_fx=[speech_bubble("Only broken one?", 540, 545, w(91), 1.05, tail=(-25, 110))],
    trans_in=None,
))
D.sfx += [{"time": w(90), "type": "heartbeat", "gain": 0.65}]

# ---------------------------------------------------------------------------
# S09 CRUSH THE PILL (w97-108, 27.34-31.64s): Freeze -> stare -> CRUSH into golden dust!
# ---------------------------------------------------------------------------
t0, t1 = w(97, -0.04), w(109, -0.04)
T_CRUSH = w(105)
dk = [
    K(t0, "hold_pill", "shock", x=530, y=1520, **DORA_ST, **look(-0.35, -0.70, 0.10)),
    K(w(99), "hold_pill", "sad", dur=0.26, x=530, y=1520, shine=0.95, **look(0.32, 0.72, 0.12)),
    K(w(103), "hold_pill", "resolve", dur=0.20, x=530, y=1520, arm_r_tgt=(152, -284),
      **look(0.24, 0.55, 0.15)),
    K(T_CRUSH, "crush_pill", "resolve", dur=0.08, ease="cubic", x=530, y=1520,
      **look(0.0, 0.0, 0.35)),
    K(w(107, 0.12), "stand", "sad", dur=0.28, ease="inout", x=530, y=1520,
      arm_l_tgt=(-68, -238), arm_r_tgt=(68, -238), prop_mid=None, shine=1.0,
      head_tilt=8, **look(0.0, 0.0, 0.45)),
]
shots.append(Shot(
    "s09_crush", t0, t1, tod="sunset", set="room",
    cams=[
        Cam(t0, 1.24, 530, 1130, "linear"),
        Cam(w(101), 1.56, 585, 1165, "inout"),                # tracks eye gaze toward glowing Restore Pill
        Cam(w(104, 0.12), 1.62, 575, 1170, "linear"),
        Cam(T_CRUSH + 0.10, 1.86, 530, 1225, "whip"),         # punchy whip lifting clenched fists clear above caption!
        Cam(t1, 1.58, 530, 1165, "inout"),
    ],
    actors=[ActorTrack(dora, dk, z=2, seed=8)],
    overlays=[
        warm_sun(0.26),
        shock_ticks(530, 910, w(98), 0.65, r=108, col="#2A1E18"),
        tv_glow(lambda _t: (720, 1200), t0, strength=0.45, col=(1.0, 0.80, 0.88)),
        reveal_flash(T_CRUSH, dur=0.26, col=(1.0, 0.94, 0.78), peak=0.76),
        crumbs(530, 1265, T_CRUSH, dur=0.90, n=20, seed=7, col="#F8D048"),
        crumbs(530, 1265, T_CRUSH + 0.04, dur=0.85, n=14, seed=13, col="#FF68A6"),
    ],
    shakes=[(T_CRUSH, 22)],
    trans_in="tear_slide_rl", trans_dur=0.26,
))
D.sfx += [
    {"time": w(98), "type": "heartbeat", "gain": 0.70},
    {"time": w(102), "type": "riser", "gain": 0.55},
    {"time": T_CRUSH, "type": "thump", "gain": 0.95},
    {"time": T_CRUSH + 0.03, "type": "glass_crack", "gain": 0.72},
]

# ---------------------------------------------------------------------------
# S10 REFRAME (w109-121, 31.64-35.60s): Stayed imperfect so Nobita wasn't alone -> whip push-in!
# ---------------------------------------------------------------------------
t0, t1 = w(109, -0.04), w(122, -0.04)
dk = [
    K(t0, "hands_chest", "sad_smile", x=540, y=1520, **DORA_ST, shine=1.0, blush=0.18,
      head_tilt=-4, **look(0.0, 0.0)),
    K(w(116), "hands_chest", "teary", dur=0.28, x=540, y=1520, shine=1.0, blush=0.24,
      head_tilt=-6, **look(0.0, 0.0)),
    K(w(119), "hands_chest", "sad_smile", dur=0.28, x=540, y=1520, shine=1.0, blush=0.35,
      head_tilt=4, **look(0.0, 0.0)),
]
shots.append(Shot(
    "s10_reframe", t0, t1, tod="sunset", set="room",
    cams=[
        Cam(t0, 1.44, 540, 1110, "linear"),
        Cam(w(116), 1.66, 540, 1085, "inout"),
        Cam(w(117, 0.16), 2.15, 540, 1072, "whip"),           # heartfelt whip push-in on Doraemon's teary smile!
        Cam(t1, 2.26, 540, 1066, "linear"),
    ],
    actors=[ActorTrack(dora, dk, z=2, seed=8)],
    overlays=[
        warm_sun(0.32),
        light_shafts(330, 790, 300, 1500, 350, 0.15),
        ambient_dust(14, seed=9, strength=0.45),
    ],
    trans_in=None,
))
D.sfx += [{"time": w(117), "type": "heartbeat", "gain": 0.65}]

# ---------------------------------------------------------------------------
# S11 CLOSET DISCOVERY (w122-132, 35.60-39.36s): Years later -> night closet -> empty pillbox!
# ---------------------------------------------------------------------------
t0, t1 = w(122, -0.04), w(133, -0.04)
nk = [
    K(t0, "stand", "neutral", x=300, y=1520, **NOBI_ST, **look(0.42, 0.80)),
    K(w(124), "stand", "neutral", dur=1.05, gait="walk", ease="linear", x=620, y=1520,
      walk_steps=4, **look(0.45, 0.85)),
    K(w(129), "hold_box", "surprised", dur=0.22, ease="back", x=560, y=1520,
      **look(0.0, 0.0, 0.55)),
]
shots.append(Shot(
    "s11_closet", t0, t1, tod="night", set="room", set_kw=dict(closet_open=True),
    cams=[
        Cam(t0, 1.04, 540, 1140, "linear"),
        Cam(w(128), 1.24, 610, 1125, "inout"),
        Cam(t1, 1.54, 560, 1120, "cubic"),
    ],
    actors=[ActorTrack(nobi, nk, z=2, seed=10)],
    bg_layers=[floor_litter((100, 1440, 980, 1840), n=10, seed=11, kind="paper", tod="night")],
    overlays=[citation_tag("YEARS LATER", x=275, y=460, t0=w(122, 0.055), dur=2.2, size=30)],
    trans_in="split", trans_dur=0.38,
))
D.sfx += [
    {"time": w(124), "type": "step", "gain": 0.35},
    {"time": w(124, 0.35), "type": "step", "gain": 0.35},
    {"time": w(124, 0.70), "type": "step", "gain": 0.35},
    {"time": w(129), "type": "pop", "gain": 0.50},
    {"time": w(131), "type": "paper_rustle", "gain": 0.55},
]

# ---------------------------------------------------------------------------
# S12 REALIZATION (w133-144, 39.36-43.04s): Whip-zoom on "EAR RESTORE" -> tears flood glasses!
# ---------------------------------------------------------------------------
t0, t1 = w(133, -0.04), w(145, -0.04)
nk = [
    K(t0, "hold_box", "surprised", x=560, y=1520, **NOBI_ST, head_tilt=10, **look(0.0, 0.0, 0.60)),
    K(w(139), "hold_box", "cry", dur=0.16, ease="back", x=560, y=1520, tears=1.0, shine=1.0,
      sob=0.65, head_tilt=4, **look(0.0, 0.0, 0.30)),
    K(w(142), "hold_box", "wail", dur=0.22, x=560, y=1520, tears=1.0, sob=0.80, head_tilt=2),
]
shots.append(Shot(
    "s12_realize", t0, t1, tod="night", set="room", set_kw=dict(closet_open=True),
    cams=[
        Cam(t0, 1.54, 560, 1120, "linear"),
        Cam(w(135, 0.10), 2.15, 560, 1195, "whip"),           # FAST WHIP-ZOOM right onto "EAR RESTORE" box!
        Cam(w(138, 0.25), 2.18, 560, 1195, "linear"),
        Cam(w(139, 0.16), 2.04, 560, 1125, "whip"),           # whip-shift framing flooding tears + box clear of caption!
        Cam(t1, 2.14, 560, 1115, "linear"),
    ],
    actors=[ActorTrack(nobi, nk, z=2, seed=10)],
    bg_layers=[floor_litter((100, 1440, 980, 1840), n=10, seed=11, kind="paper", tod="night")],
    overlays=[shock_ticks(560, 825, w(139, 0.05), 0.78, r=96, col="#FFF6D6")],
    trans_in=None,
))
D.sfx += [
    {"time": w(135), "type": "whoosh", "gain": 0.65},
    {"time": w(139), "type": "heartbeat", "gain": 0.80},
    {"time": w(141), "type": "boom", "gain": 0.45},
]

# ---------------------------------------------------------------------------
# S13 CUTTING PAPER EARS (w145-157, 43.04-47.06s): Cozy night craft -> tapes yellow paper ears on!
# ---------------------------------------------------------------------------
t0, t1 = w(145, -0.04), w(158, -0.04)
nk = [
    K(t0, "cut_paper", "determined", x=540, y=1520, **NOBI_ST, blush=0.22, **look(0.0, 0.0, 0.45)),
    K(w(148), "cut_paper", "determined", dur=0.12, x=540, y=1520, arm_r_tgt=(68, -368), prop_mid_rot=-7),
    K(w(149), "cut_paper", "determined", dur=0.12, x=540, y=1520, arm_r_tgt=(86, -352), prop_mid_rot=6),
    K(w(150, 0.10), "cut_paper", "smile", dur=0.12, x=540, y=1520, arm_r_tgt=(68, -368), prop_mid_rot=-6),
    K(w(151, 0.10), "cut_paper", "smile", dur=0.12, x=540, y=1520, arm_r_tgt=(86, -352), prop_mid_rot=5),
    K(w(152, 0.10), "cut_paper", "happy", dur=0.14, x=540, y=1520, arm_r_tgt=(68, -368), prop_mid_rot=-5),
    # Tapes the crooked yellow paper cat ears onto his own head!
    K(w(155), "stand", "happy", dur=0.18, ease="back", x=540, y=1520,
      arm_l_tgt=(-96, -595), arm_r_tgt=(96, -595), prop_mid=None,
      paper_ears=1.0, blush=0.45, head_tilt=-4, **look(0.0, 0.0)),
]
shots.append(Shot(
    "s13_cut", t0, t1, tod="night", set="room", set_kw=dict(closet_open=False),
    cams=[
        Cam(t0, 1.30, 540, 1135, "linear"),
        Cam(w(150), 1.72, 540, 1145, "inout"),                # close on busy craft scissors & yellow paper!
        Cam(w(155, 0.18), 1.62, 540, 1005, "cubic"),          # tilts up smoothly to reveal taped paper ears!
        Cam(t1, 1.72, 540, 995, "linear"),
    ],
    actors=[ActorTrack(nobi, nk, z=2, seed=11)],
    bg_layers=[floor_litter((160, 1460, 920, 1820), n=12, seed=22, kind="paper", tod="day")],
    props=[
        (6, sparkle(455, 860, w(155), 32, col=(1.0, 0.94, 0.52))),
        (6, sparkle(625, 860, w(155, 0.12), 32, col=(1.0, 0.94, 0.52))),
    ],
    overlays=[
        warm_sun(0.32, center=(540, 1080)),                   # cozy late-night desk lamp warmth!
        crumbs(540, 1185, w(148), dur=0.70, n=10, seed=19, col="#FAD634"),
        crumbs(540, 1185, w(151), dur=0.70, n=10, seed=23, col="#FAD634"),
    ],
    trans_in="tear_slide_lr", trans_dur=0.26,
))
D.sfx += [
    {"time": w(148), "type": "pop", "gain": 0.40},
    {"time": w(151), "type": "paper_rustle", "gain": 0.55},
    {"time": w(155), "type": "pop", "gain": 0.55},
    {"time": w(155, 0.05), "type": "sparkle", "gain": 0.60},
]

# ---------------------------------------------------------------------------
# S14 PAYOFF (w158-end, 47.06-51.51s): "Now we match!" -> BOTH burst out crying happily!
# ---------------------------------------------------------------------------
t0, t1 = w(158, -0.04), DUR + 0.08
nk = [
    K(t0, "proud_match", "laugh", x=345, y=1520, s=0.95, sit=0.0, legs_hidden=False,
      paper_ears=1.0, blush=0.45, **look(0.35, 0.70)),
    K(w(163), "proud_match", "laugh", dur=0.14, ease="back", x=355, y=1520, bob=-16,
      paper_ears=1.0, blush=0.55, **look(0.38, 0.75)),
    K(w(164, 0.15), "proud_match", "laugh", dur=0.16, x=355, y=1520, bob=0,
      paper_ears=1.0, blush=0.55, **look(0.38, 0.75)),
    K(w(167), "proud_match", "joy_cry", dur=0.38, ease="back", x=415, y=1520,
      paper_ears=1.0, tears=1.0, blush=0.65, sob=0.45, **look(0.30, 0.60)),
]
dk = [
    K(t0, "stand", "surprised", x=855, y=1520, s=1.00, sit=0.0, legs_hidden=False,
      yellow_ears=0.0, yellow_body=0.0, **look(-0.42, -0.80)),
    K(w(159), "stand", "surprised", dur=0.55, gait="walk", ease="linear", x=745, y=1520,
      walk_steps=2, **look(-0.42, -0.80)),
    K(w(162), "hands_chest", "teary", dur=0.22, ease="back", x=745, y=1520, shine=1.0,
      blush=0.30, **look(-0.40, -0.75)),
    K(w(167), "hug_cry", "joy_cry", dur=0.36, ease="back", x=680, y=1520, tears=1.0,
      blush=0.65, sob=0.50, **look(-0.28, -0.55)),
]
shots.append(Shot(
    "s14_payoff", t0, t1, tod="sunset", set="room",
    cams=[
        Cam(t0, 1.38, 370, 1080, "linear"),                   # opens tight on beaming Nobita + yellow paper ears!
        Cam(w(160, 0.25), 1.04, 545, 1140, "cubic"),          # pulls smoothly into clean two-shot for the bubble!
        Cam(w(166), 1.06, 545, 1140, "inout"),
        Cam(w(168, 0.15), 1.44, 550, 1160, "inout"),          # heartwarming push-in lifting BOTH faces & arms clear!
        Cam(t1, 1.52, 550, 1150, "linear"),
    ],
    actors=[
        ActorTrack(nobi, nk, z=2, seed=11, talk=[(w(163), we(165))]),
        ActorTrack(dora, dk, z=3, seed=8),
    ],
    props=[
        (6, sparkle(355, 865, w(163), 34, col=(1.0, 0.94, 0.55))),
        (6, sparkle(545, 1020, w(167), 38, col=(1.0, 0.95, 0.60))),
        (6, sparkle(685, 985, w(169), 34, col=(1.0, 0.95, 0.60))),
    ],
    overlays=[
        warm_sun(0.36),
        light_shafts(330, 790, 300, 1500, 320, 0.16),
        ambient_dust(16, seed=12, strength=0.45),
        shock_ticks(745, 920, w(162), 0.65, r=104, col="#2A1E18"),
    ],
    screen_fx=[speech_bubble("Now we match!", 430, 505, w(162, 0.20), 0.95, tail=(-38, 95))],
    trans_in="whip_rl", trans_dur=0.26,
))
D.sfx += [
    {"time": w(158), "type": "pop", "gain": 0.50},
    {"time": w(159, 0.15), "type": "step", "gain": 0.30},
    {"time": w(159, 0.42), "type": "step", "gain": 0.30},
    {"time": w(163), "type": "sparkle", "gain": 0.65},
    {"time": w(167), "type": "sparkle", "gain": 0.70},
    {"time": w(168), "type": "pop", "gain": 0.45},
]

D.shots = shots

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip", nargs=2, type=float, default=None)
    ap.add_argument("--out", default=os.path.join(EP_DIR, "out"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.check:
        n = 30
        times = [min(DUR - 0.15, 0.25 + i * (DUR - 0.5) / (n - 1)) for i in range(n)]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=260))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, workers=a.workers, cover_t=1.25, script_path=os.path.abspath(__file__))
