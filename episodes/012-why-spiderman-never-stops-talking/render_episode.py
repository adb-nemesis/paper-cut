#!/usr/bin/env python3
"""
Episode 012 — "Why Spider-Man Never Stops Talking Mid-Fight" (v3.1 Clean Snappy 30fps Pipeline).

14 visual action beats synced to 180 Whisper words (53.31s, 202.6 WPM Aiden VO):
  S01 Hook (0.00-4.35s)       : Sunset NYC street pull-out, VillainBrute roar, Spider-Man web_shoot & quip
  S02 Punches (4.35-8.12s)    : VillainBrute smash_punch slams Spidey into brick wall ("SMASH!"), bounces back w/ pun
  S03 Question (8.12-11.48s)  : Fast whip-zoom onto Spidey's narrowing pensive lenses
  S04 Alley (11.48-14.82s)    : Iris portal into cold rainy night alley — Uncle Ben lying still, unmasked Peter kneeling
  S05 Silence (14.82-18.72s)  : Gunshot sky flash -> fast whip-zoom onto haunted Peter ("terrifying silence")
  S06 Froze (18.72-22.52s)    : Pulling back to lonely pouring rain as shaking Peter sobs silently
  S07 Vow (22.52-26.02s)      : Flash transition — Peter pulls mask back on & rises with fierce resolve
  S08 Battle (26.02-28.94s)   : Whip-LR into stormy night NYC street — Brute smashes asphalt, kid visible by taxi
  S09 Kid (28.94-33.28s)      : Smooth dramatic whip-pan left to dented yellow taxi revealing terrified kid covering ears
  S10 Jokes (33.28-37.16s)    : Hard cut — Spidey spots kid (wide lenses + shock ticks!), yells "Knock knock!" to distract Brute
  S11 Reframe (37.16-40.96s)  : Center-rip split — bruised Spidey looking back warmly + "NEVER THAT SILENCE" Uncle Ben polaroid
  S12 After (40.96-45.46s)    : Tear-slide RL into rainy night alley — bruised Spidey limps toward green dumpster
  S13 Knock (45.46-49.82s)    : Spidey kneels under golden amber streetlamp ("Orange you glad?", happy curved lenses!), kid peeks up
  S14 Payoff (49.82-53.31s)   : Kid giggles through tears offering crayon_drawing -> Spidey cradles it warmly in golden glow
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

import toon_cast  # noqa: E402, F401 - initialize base cast before subpackage import
import sets_spiderman  # noqa: E402, F401 - registers ny_street_fight & ny_alley
from cast.spiderman import (ScaredKid, SpiderMan, UncleBen, VillainBrute,  # noqa: E402
                            draw_crayon_drawing)
from toon_director import Cam, Director, Shot, beat_cams  # noqa: E402
from toon_fx import (K, anger_vein, callout, crumbs, look, mini_scene, polaroid_card,  # noqa: E402
                     rain_overlay, reveal_flash, shock_ticks, sparkle, speech_bubble,
                     storm_lightning, warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(
    EP_DIR,
    hook_text="WHY SPIDER-MAN NEVER SHUTS UP?",
    slug="why_spiderman_never_stops_talking",
    look="v3",
    hook_tag="MARVEL HEADCANON",
)
w, we = D.w, D.we
DUR = D.duration

spidey, ben, kid, brute = SpiderMan(), UncleBen(), ScaredKid(), VillainBrute()
SP_ST = dict(s=0.98, sit=0.0, legs_hidden=False, mask_off=0.0, bruised=0.0)
BRUTE_ST = dict(s=0.90, sit=0.0, legs_hidden=False, flip=True)
KID_ST = dict(s=0.96, sit=0.0, legs_hidden=False)


def head_y(y, s, neck=-504, up=108, sit_drop=0.0):
    return y + (sit_drop + neck - up) * s


SP_FACE = head_y(1510, 0.98, -504, 108)
SP_KNEEL_FACE = head_y(1445, 0.98, -504, 108, sit_drop=152)
shots = []

# ---------------------------------------------------------------------------
# S01 HOOK (w0-w12, 0.00-4.35s): Sunset NYC street pull-out -> Brute roar -> web_shoot -> quip!
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(13, -0.05)
spk = [
    K(0.0, "joke_shrug", "quip", x=345, y=1510, **SP_ST, **look(0.32, 0.65)),
    K(w(2), "stand", "determined", dur=0.18, ease="back", x=340, **look(0.42, 0.85)),
    K(w(6), "web_shoot", "determined", dur=0.14, ease="cubic", x=355, **look(0.42, 0.85)),
    K(w(10), "joke_shrug", "warm_smile", dur=0.18, ease="back", x=350, **look(0.30, 0.65)),
]
brk = [
    K(0.0, "stand", "menace", x=910, y=1520, **BRUTE_ST, **look(-0.4, -0.8)),
    K(w(1), "stand", "menace", dur=1.05, gait="walk", ease="linear", x=765, walk_steps=2, **look(-0.4, -0.8)),
    K(w(4), "roar_rage", "rage", dur=0.18, ease="back", x=755, **look(-0.4, -0.8)),
    K(w(8), "stand", "menace", dur=0.22, x=745, **look(-0.45, -0.85)),
]
shots.append(Shot(
    "s01_hook", t0, t1, tod="sunset", set="ny_street_fight", set_kw=dict(rubble=True),
    cams=[
        Cam(0.0, 1.72, 355, 965, "linear"),                   # snappy Naman hook pull-out from Spider-Man!
        Cam(w(4), 1.02, 540, 1140, "cubic"),                  # reveals sunset NYC skyline + charging Brute!
        Cam(w(8), 1.18, 520, 1120, "inout"),                  # tracks web_shoot clash
        Cam(t1, 1.34, 460, 1085, "inout"),                    # pushes gently onto Spidey cracking bad jokes!
    ],
    actors=[
        ActorTrack(brute, brk, z=1, seed=7),
        ActorTrack(spidey, spk, z=2, seed=3),
    ],
    overlays=[
        warm_sun(0.24, center=(540, 420)),
        crumbs(740, 1120, w(4), dur=0.65, n=12, seed=5, col="#5E5678"),
    ],
    shakes=[(w(4, 0.04), 16)],
    trans_in=None,
))
D.sfx += [
    {"time": 0.06, "type": "whoosh", "gain": 0.50},
    {"time": w(4), "type": "boom", "gain": 0.80},
    {"time": w(6), "type": "pop", "gain": 0.65},
    {"time": w(6, 0.03), "type": "whoosh", "gain": 0.60},
    {"time": w(10), "type": "pop", "gain": 0.50},
]

# ---------------------------------------------------------------------------
# S02 PUNCHES & PUN (w13-w25, 4.35-8.12s): Brute smash_punch -> brick wall slam -> bounces back!
# ---------------------------------------------------------------------------
t0, t1 = w(13, -0.05), w(26, -0.04)
T_SLAM = w(14, 0.02)
spk = [
    K(t0, "stand", "surprised", x=455, y=1510, **SP_ST, **look(0.45, 0.85)),
    K(T_SLAM, "hit_recoil", "shock", dur=0.14, ease="cubic", x=275, bruised=0.45, **look(0.35, 0.75)),
    K(w(17), "hit_recoil", "hurt", dur=0.22, x=265, bruised=0.50, **look(0.35, 0.75)),
    K(w(20), "joke_shrug", "quip", dur=0.20, ease="back", x=375, bruised=0.50, **look(0.40, 0.80)),
    K(w(22), "web_shoot", "warm_smile", dur=0.14, ease="back", x=405, bruised=0.50, **look(0.42, 0.85)),
    K(w(24), "joke_shrug", "warm_smile", dur=0.18, ease="back", x=410, bruised=0.50, **look(0.30, 0.65)),
]
brk = [
    K(t0, "stand", "menace", x=730, y=1520, **BRUTE_ST, **look(-0.45, -0.85)),
    K(T_SLAM, "smash_punch", "rage", dur=0.09, ease="cubic", x=645, **look(-0.45, -0.85)),
    K(w(19), "stand", "menace", dur=0.24, x=695, **look(-0.45, -0.85)),
    K(w(23), "roar_rage", "rage", dur=0.18, ease="back", x=705, **look(-0.45, -0.85)),
]
shots.append(Shot(
    "s02_punches", t0, t1, tod="sunset", set="ny_street_fight", set_kw=dict(rubble=True),
    cams=[
        Cam(t0, 1.16, 560, 1125, "linear"),
        Cam(w(15), 1.46, 365, 1060, "whip"),                  # whips left with Spider-Man slamming into wall!
        Cam(w(19), 1.24, 465, 1110, "inout"),
        Cam(w(22), 1.32, 470, 1095, "cubic"),
        Cam(t1, 1.44, 445, 1045, "inout"),
    ],
    actors=[
        ActorTrack(brute, brk, z=1, seed=7),
        ActorTrack(spidey, spk, z=2, seed=3),
    ],
    overlays=[
        warm_sun(0.22, center=(540, 420)),
        reveal_flash(T_SLAM, dur=0.22, col=(1.0, 0.90, 0.72), peak=0.72),
        crumbs(220, 1020, T_SLAM + 0.04, dur=0.70, n=18, seed=11, col="#B85A42"),
        anger_vein(790, 810, w(23), dur=1.25, size=1.05),
    ],
    screen_fx=[callout("SMASH!", 670, 560, T_SLAM, dur=0.95, angle=-7)],
    shakes=[(T_SLAM, 24)],
    trans_in=None,
))
D.sfx += [
    {"time": w(13, 0.25), "type": "whoosh", "gain": 0.55},
    {"time": T_SLAM, "type": "boom", "gain": 0.92},
    {"time": T_SLAM + 0.04, "type": "thump", "gain": 0.85},
    {"time": T_SLAM + 0.07, "type": "glass_crack", "gain": 0.45},
    {"time": w(20), "type": "pop", "gain": 0.60},
    {"time": w(22), "type": "whoosh", "gain": 0.60},
]

# ---------------------------------------------------------------------------
# S03 THE QUESTION (w26-w35, 8.12-11.48s): Fast whip-zoom onto Spidey's narrowing pensive lenses!
# ---------------------------------------------------------------------------
t0, t1 = w(26, -0.04), w(36, -0.04)
spk = [
    K(t0, "joke_shrug", "quip", x=540, y=1510, s=1.00, bruised=0.48, **look(0.08, 0.15)),
    K(w(30), "stand", "neutral", dur=0.24, ease="inout", x=540, bruised=0.48, brow=0.15, lid=0.12, **look(0.0, 0.0)),
    K(w(32), "stand", "sad", dur=0.32, ease="inout", x=540, bruised=0.48,
      brow=0.88, lid=0.12, shine=0.95, head_tilt=7, **look(-0.08, -0.15, 0.18)),
]
shots.append(Shot(
    "s03_question", t0, t1, tod="sunset", set="ny_street_fight", set_kw=dict(rubble=True),
    bg_blur=2.2,
    cams=[
        Cam(t0, 1.24, 540, 1075, "linear"),
        Cam(w(31), 1.66, 540, 975, "cubic"),
        Cam(w(33, 0.10), 2.34, 540, SP_FACE + 20, "whip"),    # fast whip-zoom onto pensive narrowing lenses!
        Cam(t1, 2.48, 540, SP_FACE + 16, "linear"),
    ],
    actors=[ActorTrack(spidey, spk, z=2, seed=3)],
    trans_in=None,
))
D.sfx += [
    {"time": w(26), "type": "whoosh", "gain": 0.45},
    {"time": w(32), "type": "riser", "gain": 0.55},
    {"time": w(35), "type": "heartbeat", "gain": 0.70},
]

# ---------------------------------------------------------------------------
# S04 ALLEY FLASHBACK (w36-w48, 11.48-14.82s): Iris portal -> Uncle Ben fallen + unmasked Peter!
# ---------------------------------------------------------------------------
t0, t1 = w(36, -0.04), w(49, -0.04)
pk = [
    K(t0, "kneel_grief", "sad", x=370, y=1445, s=0.98, mask_off=1.0, bruised=0.35,
      tears=0.25, sob=0.35, **look(0.32, 0.65, 0.35)),
    K(w(43), "kneel_grief", "teary", dur=0.30, x=370, y=1445, mask_off=1.0, bruised=0.35,
      tears=0.60, sob=0.55, head_tilt=16, **look(0.35, 0.70, 0.35)),
]
bk = [
    K(t0, "lie_alley", "sleep", x=655, y=1435, s=0.92),
]
shots.append(Shot(
    "s04_alley", t0, t1, tod="night", set="ny_alley", flashback=0.32,
    cams=[
        Cam(t0, 1.06, 540, 1140, "linear"),
        Cam(w(43), 1.28, 535, 1225, "inout"),
        Cam(t1, 1.44, 520, 1265, "inout"),
    ],
    actors=[
        ActorTrack(ben, bk, z=1, seed=9),
        ActorTrack(spidey, pk, z=2, seed=3),
    ],
    bg_layers=[storm_lightning([11.90], dur=0.22, seed=19)],
    overlays=[rain_overlay(0.45, count=52)],
    trans_in="iris_portal", trans_dur=0.38,
))
D.sfx += [
    {"time": 11.90, "type": "thunder", "gain": 0.55},
    {"time": w(43), "type": "heartbeat", "gain": 0.65},
]

# ---------------------------------------------------------------------------
# S05 TERRIFYING SILENCE (w49-w60, 14.82-18.72s): Gunshot flash -> FAST WHIP-ZOOM on silence!
# ---------------------------------------------------------------------------
t0, t1 = w(49, -0.04), w(61, -0.04)
pk = [
    K(t0, "kneel_grief", "teary", x=370, y=1445, s=0.98, mask_off=1.0, bruised=0.35,
      tears=0.65, sob=0.55, head_tilt=14, **look(0.32, 0.65, 0.30)),
    K(w(54), "kneel_grief", "shock", dur=0.12, ease="back", x=365, y=1445, mask_off=1.0, bruised=0.35,
      tears=0.75, sob=0.40, head_tilt=-4, **look(0.15, 0.30, 0.0)),
    K(w(58), "kneel_grief", "teary", dur=0.22, x=365, y=1445, mask_off=1.0, bruised=0.35,
      tears=0.90, sob=0.70, shine=1.0, head_tilt=6, **look(0.0, 0.0, 0.10)),
]
bk = [K(t0, "lie_alley", "sleep", x=655, y=1435, s=0.92)]
shots.append(Shot(
    "s05_silence", t0, t1, tod="night", set="ny_alley", flashback=0.32,
    cams=[
        Cam(t0, 1.44, 520, 1265, "linear"),
        Cam(w(54), 1.48, 510, 1255, "inout"),
        Cam(w(57), 1.58, 465, 1225, "inout"),
        Cam(w(58, 0.15), 2.30, 365, SP_KNEEL_FACE + 45, "whip"),  # FAST WHIP-ZOOM onto haunted Peter!
        Cam(t1, 2.42, 365, SP_KNEEL_FACE + 40, "linear"),
    ],
    actors=[
        ActorTrack(ben, bk, z=1, seed=9),
        ActorTrack(spidey, pk, z=2, seed=3),
    ],
    overlays=[
        rain_overlay(0.45, count=52),
        reveal_flash(w(54), dur=0.22, col=(0.94, 0.96, 1.0), peak=0.72),
        shock_ticks(365, SP_KNEEL_FACE - 135, w(58), dur=0.85, r=92, col="#FFF6D6"),
    ],
    shakes=[(w(54), 14)],
    trans_in=None,
))
D.sfx += [
    {"time": w(54), "type": "boom", "gain": 0.78},
    {"time": w(58), "type": "heartbeat", "gain": 0.85},
    {"time": w(60), "type": "heartbeat", "gain": 0.70},
]

# ---------------------------------------------------------------------------
# S06 FROZEN IN RAIN (w61-w73, 18.72-22.52s): Lonely pull-back as shaking Peter sobs in silence!
# ---------------------------------------------------------------------------
t0, t1 = w(61, -0.04), w(74, -0.04)
pk = [
    K(t0, "kneel_grief", "cry", x=370, y=1445, s=0.98, mask_off=1.0, bruised=0.35,
      tears=1.0, sob=0.80, head_tilt=12, **look(0.18, 0.35, 0.25)),
    K(w(68), "kneel_grief", "grief", dur=0.28, x=370, y=1445, mask_off=1.0, bruised=0.35,
      tears=1.0, sob=0.95, head_tilt=18, **look(0.15, 0.25, 0.35)),
]
bk = [K(t0, "lie_alley", "sleep", x=655, y=1435, s=0.92)]
shots.append(Shot(
    "s06_froze", t0, t1, tod="night", set="ny_alley", flashback=0.30,
    cams=[
        Cam(t0, 2.28, 370, SP_KNEEL_FACE + 42, "linear"),
        Cam(w(67), 1.56, 465, 1225, "inout"),
        Cam(t1, 1.16, 535, 1205, "cubic"),                    # lonely pull-out revealing vast cold rainy alley
    ],
    actors=[
        ActorTrack(ben, bk, z=1, seed=9),
        ActorTrack(spidey, pk, z=2, seed=3),
    ],
    overlays=[rain_overlay(0.48, count=56)],
    trans_in=None,
))
D.sfx += [
    {"time": w(65), "type": "thunder", "gain": 0.45},
    {"time": w(70), "type": "heartbeat", "gain": 0.72},
]

# ---------------------------------------------------------------------------
# S07 THE VOW (w74-w86, 22.52-26.02s): Peter pulls mask back on & rises with fierce resolve!
# ---------------------------------------------------------------------------
t0, t1 = w(74, -0.04), w(87, -0.04)
T_MASK = w(81, -0.02)
spk = [
    K(t0, "kneel_grief", "cry", x=540, y=1510, s=1.00, mask_off=1.0, bruised=0.35,
      tears=0.85, sob=0.50, head_tilt=14, **look(0.0, 0.0, 0.25)),
    K(w(78), "kneel_grief", "sad", dur=0.26, x=540, mask_off=1.0, bruised=0.35,
      tears=0.35, sob=0.15, brow=-0.45, head_tilt=2, **look(0.0, 0.0, 0.0)),
    K(T_MASK, "stand", "determined", dur=0.16, ease="back", x=540, mask_off=0.0, bruised=0.35,
      brow=-0.88, lid=0.24, tears=0.0, sob=0.0, head_tilt=0, **look(0.0, 0.0, 0.0)),
]
shots.append(Shot(
    "s07_vow", t0, t1, tod="night", set="ny_alley", flashback=0.12,
    cams=[
        Cam(t0, 1.48, 540, 1185, "linear"),
        Cam(T_MASK, 1.78, 540, 1085, "cubic"),
        Cam(w(83), 2.08, 540, SP_FACE + 28, "whip"),          # rises boldly onto determined masked lenses!
        Cam(t1, 2.24, 540, SP_FACE + 20, "linear"),
    ],
    actors=[ActorTrack(spidey, spk, z=2, seed=3)],
    overlays=[
        rain_overlay(0.38, count=44),
        reveal_flash(T_MASK - 0.04, dur=0.26, col=(1.0, 0.96, 0.92), peak=0.78),
    ],
    shakes=[(T_MASK, 10)],
    trans_in=None,
))
D.sfx += [
    {"time": w(78), "type": "riser", "gain": 0.55},
    {"time": T_MASK, "type": "whoosh", "gain": 0.65},
    {"time": T_MASK + 0.02, "type": "thump", "gain": 0.72},
]

# ---------------------------------------------------------------------------
# S08 STORMY BATTLE REFRAME (w87-w98, 26.02-28.94s): Whip-LR into stormy night street fight!
# ---------------------------------------------------------------------------
t0, t1 = w(87, -0.04), w(99, -0.04)
T_TEAR = w(93)
spk = [
    K(t0, "web_shoot", "determined", x=510, y=1510, s=0.96, bruised=0.40, **look(0.42, 0.85)),
    K(T_TEAR, "hit_recoil", "surprised", dur=0.14, ease="cubic", x=440, bruised=0.50, **look(0.42, 0.85)),
    K(w(97), "stand", "determined", dur=0.18, ease="back", x=465, bruised=0.50, **look(0.42, 0.85)),
]
brk = [
    K(t0, "roar_rage", "rage", x=805, y=1520, **BRUTE_ST, **look(-0.45, -0.85)),
    K(T_TEAR, "smash_punch", "rage", dur=0.10, ease="cubic", x=730, **look(-0.45, -0.85)),
    K(w(97), "roar_rage", "rage", dur=0.22, x=755, **look(-0.45, -0.85)),
]
# Kid already visible trembling by the dented yellow NYC taxi on the left!
kdk = [
    K(t0, "crouch_ears", "terrified", x=245, y=1350, s=0.86, sob=0.90, tears=0.55),
]
shots.append(Shot(
    "s08_fight", t0, t1, tod="night", set="ny_street_fight", set_kw=dict(rubble=True),
    cams=[
        Cam(t0, 1.12, 580, 1135, "linear"),
        Cam(T_TEAR, 1.02, 525, 1150, "cubic"),                # pulls wide revealing the whole street + kid on left!
        Cam(t1, 1.14, 465, 1155, "inout"),                    # starts drifting left toward the smashed taxi
    ],
    actors=[
        ActorTrack(kid, kdk, z=1, seed=11),
        ActorTrack(brute, brk, z=2, seed=7),
        ActorTrack(spidey, spk, z=3, seed=3),
    ],
    bg_layers=[storm_lightning([t0 + 0.18, T_TEAR], dur=0.22, seed=23)],
    overlays=[
        crumbs(605, 1360, T_TEAR, dur=0.65, n=14, seed=13, col="#505874"),
        reveal_flash(T_TEAR, dur=0.18, col=(0.90, 0.94, 1.0), peak=0.45),
    ],
    shakes=[(T_TEAR, 22)],
    trans_in="whip_lr", trans_dur=0.26,
))
D.sfx += [
    {"time": t0 + 0.15, "type": "thunder", "gain": 0.50},
    {"time": T_TEAR, "type": "boom", "gain": 0.88},
    {"time": T_TEAR + 0.04, "type": "thump", "gain": 0.80},
]

# ---------------------------------------------------------------------------
# S09 KID BEHIND SMASHED TAXI (w99-w111, 28.94-33.28s): Smooth dramatic pan/whip left to taxi!
# ---------------------------------------------------------------------------
t0, t1 = w(99, -0.04), w(112, -0.04)
kdk = [
    K(t0, "crouch_ears", "terrified", x=270, y=1355, s=0.92, sob=0.85, tears=0.50, sweat=1.0),
    K(w(107), "crouch_ears", "terrified", dur=0.16, ease="back", x=270, y=1355,
      sob=1.0, tears=0.75, sweat=1.0, head_tilt=7),
]
brk = [
    K(t0, "stand", "menace", x=840, y=1520, **BRUTE_ST, **look(-0.45, -0.85)),
    K(w(107), "smash_punch", "rage", dur=0.12, ease="cubic", x=790),
]
shots.append(Shot(
    "s09_kid", t0, t1, tod="night", set="ny_street_fight", set_kw=dict(rubble=True),
    cams=[
        Cam(t0, 1.14, 465, 1155, "linear"),
        Cam(w(102, 0.10), 1.66, 295, 1135, "whip"),           # smooth dramatic whip-pan left to dented taxi!
        Cam(w(108), 1.98, 275, 1130, "inout"),                # locks tight onto terrified kid covering ears!
        Cam(t1, 2.08, 275, 1125, "linear"),
    ],
    actors=[
        ActorTrack(brute, brk, z=1, seed=7),
        ActorTrack(kid, kdk, z=2, seed=11),
    ],
    bg_layers=[storm_lightning([w(107)], dur=0.20, seed=29)],
    shakes=[(w(107), 12)],
    trans_in=None,
))
D.sfx += [
    {"time": t0 + 0.04, "type": "whoosh", "gain": 0.55},
    {"time": w(107), "type": "thunder", "gain": 0.55},
    {"time": w(108), "type": "heartbeat", "gain": 0.78},
]

# ---------------------------------------------------------------------------
# S10 SPOTS KID & YELLS SILLY JOKES (w112-w125, 33.28-37.16s): Hard cut -> shock ticks -> "Knock knock!"
# ---------------------------------------------------------------------------
t0, t1 = w(112, -0.04), w(126, -0.04)
spk = [
    K(t0, "stand", "surprised", x=520, y=1510, s=0.98, bruised=0.55, **look(-0.42, -0.85)),
    K(w(116), "stand", "shock", dur=0.10, ease="back", x=520, bruised=0.55, **look(-0.45, -0.90)),
    K(w(118), "joke_shrug", "warm_smile", dur=0.18, ease="back", x=485, bruised=0.55, **look(0.38, 0.75)),
    K(w(122), "web_shoot", "quip", dur=0.14, ease="back", x=470, bruised=0.60, **look(0.45, 0.85)),
]
brk = [
    K(t0, "stand", "menace", x=865, y=1520, **BRUTE_ST, **look(-0.45, -0.85)),
    K(w(120), "roar_rage", "rage", dur=0.18, ease="back", x=825, **look(-0.45, -0.85)),
    K(w(124), "smash_punch", "rage", dur=0.12, ease="cubic", x=790, **look(-0.45, -0.85)),
]
shots.append(Shot(
    "s10_jokes", t0, t1, tod="night", set="ny_street_fight", set_kw=dict(rubble=True),
    cams=[
        Cam(t0, 1.92, 520, SP_FACE + 45, "linear"),           # hard cut tight onto Spidey spotting the kid!
        Cam(w(117, 0.15), 1.98, 520, SP_FACE + 40, "inout"),
        Cam(w(119), 1.08, 545, 1135, "cubic"),                # snaps wide as Spidey leaps center-stage quipping!
        Cam(t1, 1.24, 535, 1105, "inout"),
    ],
    actors=[
        ActorTrack(brute, brk, z=1, seed=7),
        ActorTrack(spidey, spk, z=2, seed=3, talk=[(w(119), we(121))]),
    ],
    bg_layers=[storm_lightning([w(124)], dur=0.22, seed=41)],
    overlays=[
        shock_ticks(520, SP_FACE - 140, w(116, -0.04), dur=0.65, r=96, col="#FFF6D6"),
        reveal_flash(w(124), dur=0.22, col=(1.0, 0.88, 0.65), peak=0.52),
        anger_vein(840, 800, w(121), dur=1.25, size=1.05),
    ],
    screen_fx=[speech_bubble("Knock knock!", 330, 460, w(119), dur=1.40, tail=(115, 130))],
    shakes=[(w(124), 18)],
    trans_in=None,                                            # HARD CUT for maximum comic energy!
))
D.sfx += [
    {"time": w(116), "type": "pop", "gain": 0.65},
    {"time": w(118), "type": "whoosh", "gain": 0.60},
    {"time": w(119), "type": "pop", "gain": 0.55},
    {"time": w(124), "type": "boom", "gain": 0.85},
]

# ---------------------------------------------------------------------------
# S11 THE REFRAME (w126-w138, 37.16-40.96s): Split -> bruised Spidey + Uncle Ben memory polaroid!
# ---------------------------------------------------------------------------
t0, t1 = w(126, -0.04), w(139, -0.04)
spk = [
    K(t0, "stand", "sad_smile", x=350, y=1515, s=1.00, bruised=0.95,
      brow=0.45, lid=0.18, shine=0.90, **look(-0.22, -0.45)),
    K(w(131), "stand", "sad_smile", dur=0.28, x=350, bruised=0.95,
      brow=0.55, lid=0.16, shine=1.0, head_tilt=4, **look(-0.28, -0.55)),
    K(w(136), "stand", "warm_smile", dur=0.22, ease="back", x=355, bruised=0.95,
      head_tilt=-4, **look(-0.22, -0.45)),
]


def uncle_ben_memory(ctx, x, y, ww, hh, t):
    mini_scene(ben, "stand", "smile", bg=("#384B78", "#222E4E"), scale=0.43, dx=0)(ctx, x, y, ww, hh, t)


shots.append(Shot(
    "s11_reframe", t0, t1, tod="night", set="ny_street_fight", set_kw=dict(rubble=True),
    bg_blur=2.4,
    cams=[
        Cam(t0, 1.06, 540, 1110, "linear"),
        Cam(w(132), 1.18, 530, 1045, "inout"),
        Cam(t1, 1.28, 510, 1020, "inout"),
    ],
    actors=[ActorTrack(spidey, spk, z=2, seed=3)],
    overlays=[
        polaroid_card(uncle_ben_memory, 705, 650, w(131), t1 + 0.2, w=380, h=320, tilt=4.5,
                      caption="NEVER THAT SILENCE", sepia=True),
    ],
    trans_in="split", trans_dur=0.38,
))
D.sfx += [
    {"time": w(131), "type": "paper_rustle", "gain": 0.60},
    {"time": w(134), "type": "heartbeat", "gain": 0.65},
    {"time": w(137), "type": "sparkle", "gain": 0.48},
]

# ---------------------------------------------------------------------------
# S12 AFTER THE FIGHT (w139-w152, 40.96-45.46s): Tear-slide RL -> bruised Spidey limps in rain!
# ---------------------------------------------------------------------------
t0, t1 = w(139, -0.04), w(153, -0.04)
spk = [
    K(t0, "limp_tired", "hurt", x=915, y=1490, s=0.98, flip=True, bruised=1.0, **look(-0.40, -0.80)),
    K(w(141), "limp_tired", "hurt", dur=3.85, gait="walk", ease="linear", x=685, walk_steps=4,
      flip=True, bruised=1.0, **look(-0.38, -0.75)),
]
kdk = [
    K(t0, "crouch_ears", "terrified", x=355, y=1475, s=0.96, sob=0.85, tears=0.50),
]
shots.append(Shot(
    "s12_after", t0, t1, tod="night", set="ny_alley",
    cams=[
        Cam(t0, 1.04, 620, 1140, "linear"),
        Cam(w(147), 1.16, 560, 1170, "inout"),
        Cam(t1, 1.26, 520, 1185, "inout"),                    # tracks limping Spidey into amber lamp pool!
    ],
    actors=[
        ActorTrack(kid, kdk, z=1, seed=11),
        ActorTrack(spidey, spk, z=2, seed=3),
    ],
    overlays=[rain_overlay(0.48, count=56)],
    trans_in="tear_slide_rl", trans_dur=0.28,
))
D.sfx += [
    {"time": w(143), "type": "thunder", "gain": 0.45},
    {"time": w(145), "type": "step", "gain": 0.35},
    {"time": w(147, 0.1), "type": "step", "gain": 0.35},
    {"time": w(149, 0.1), "type": "step", "gain": 0.35},
    {"time": w(151, 0.1), "type": "step", "gain": 0.35},
]

# ---------------------------------------------------------------------------
# S13 TERRIBLE KNOCK-KNOCK JOKE (w153-w166, 45.46-49.82s): Kneels under amber streetlamp!
# ---------------------------------------------------------------------------
t0, t1 = w(153, -0.04), w(167, -0.04)
spk = [
    K(t0, "limp_tired", "hurt", x=685, y=1488, s=0.98, flip=True, bruised=1.0, **look(-0.38, -0.75)),
    K(w(156), "kneel_joke", "warm_smile", dur=0.28, ease="dissolve", x=685, y=1488,
      flip=True, bruised=1.0, **look(-0.35, -0.70)),
    K(w(161), "kneel_joke", "warm_smile", dur=0.20, ease="back", x=680, y=1488,
      flip=True, bruised=1.0, head_tilt=-12, **look(-0.35, -0.70)),
]
kdk = [
    K(t0, "crouch_ears", "terrified", x=355, y=1475, s=0.96, sob=0.75, tears=0.45),
    K(w(161), "peek_curious", "hopeful", dur=0.24, ease="back", x=360, y=1475,
      sob=0.10, tears=0.25, **look(0.35, 0.75, -0.15)),
]
shots.append(Shot(
    "s13_knock", t0, t1, tod="night", set="ny_alley",
    cams=[
        Cam(t0, 1.26, 520, 1185, "linear"),
        Cam(w(159), 1.42, 525, 1175, "inout"),
        Cam(t1, 1.54, 520, 1168, "inout"),
    ],
    actors=[
        ActorTrack(kid, kdk, z=1, seed=11),
        ActorTrack(spidey, spk, z=2, seed=3, talk=[(w(158), we(161))]),
    ],
    overlays=[rain_overlay(0.42, count=50)],
    # Timed cleanly to appear on "terrible knock-knock joke" and vanish before S14 push!
    screen_fx=[speech_bubble("Orange you glad?", 645, 445, w(158), dur=1.70, tail=(55, 135))],
    trans_in=None,
))
D.sfx += [
    {"time": w(156), "type": "step", "gain": 0.30},
    {"time": w(159), "type": "pop", "gain": 0.52},
    {"time": w(162), "type": "pop", "gain": 0.48},
]

# ---------------------------------------------------------------------------
# S14 HEARTWARMING PAYOFF (w167-end, 49.82-53.31s): Giggles -> crayon_drawing -> golden glow!
# ---------------------------------------------------------------------------
t0, t1 = w(167, -0.04), DUR + 0.08
T_HAND = w(175, -0.04)
kdk = [
    K(t0, "peek_curious", "hopeful", x=360, y=1475, s=0.96, tears=0.25, **look(0.35, 0.75, -0.10)),
    K(w(169), "giggle_offer", "giggle_tears", dur=0.22, ease="back", x=395, y=1475,
      tears=0.38, blush=0.70, **look(0.38, 0.80)),
    K(T_HAND, "stand", "joy_closed", dur=0.22, ease="back", x=405, y=1475,
      prop_mid=None, tears=0.22, blush=0.80, **look(0.38, 0.80, -0.12)),
]
spk = [
    K(t0, "kneel_joke", "warm_smile", x=680, y=1488, s=0.98, flip=True, bruised=1.0,
      **look(-0.35, -0.70)),
    K(T_HAND, "hold_drawing", "warm_smile", dur=0.22, ease="back", x=655, y=1488,
      sit=1.0, kneel_style="hero", flip=True, bruised=1.0, blush=0.32, shine=1.0,
      head_tilt=4, **look(-0.28, -0.55)),
]
shots.append(Shot(
    "s14_payoff", t0, t1, tod="night", set="ny_alley",
    cams=[
        Cam(t0, 1.54, 520, 1168, "linear"),
        Cam(w(172), 1.64, 530, 1205, "inout"),
        Cam(T_HAND + 0.15, 1.72, 540, 1235, "cubic"),
        Cam(t1, 1.80, 545, 1245, "inout"),                    # warm intimate push framing crayon_drawing ABOVE captions!
    ],
    actors=[
        ActorTrack(kid, kdk, z=1, seed=11),
        ActorTrack(spidey, spk, z=2, seed=3),
    ],
    props=[
        (4, sparkle(455, 1120, w(169), size=34, dur=0.75)),
        (4, sparkle(625, 1100, T_HAND, size=38, dur=0.95)),
        (4, sparkle(510, 1040, w(178), size=30, dur=0.90)),
    ],
    overlays=[
        rain_overlay(0.36, count=44),
        warm_sun(strength=0.30, center=(600, 900)),
    ],
    trans_in=None,
))
D.sfx += [
    {"time": w(169), "type": "sparkle", "gain": 0.55},
    {"time": T_HAND, "type": "paper_rustle", "gain": 0.55},
    {"time": w(176), "type": "sparkle", "gain": 0.68},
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
        D.render(a.out, cover_t=2.35, workers=a.workers, script_path=os.path.abspath(__file__))
