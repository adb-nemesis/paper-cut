#!/usr/bin/env python3
"""
Episode 007 — "Why Tom Never Actually Caught Jerry" (v2 toon engine remake).

Word-synced hold-and-snap acting around ONE hero prop (cheese + wooden mousetrap) in one recurring
kitchen set (day -> rainy night -> sepia flashback -> sunny morning callback).
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import Jerry, OwnerLegs, Tom, draw_cheese, draw_mousetrap, draw_suitcase  # noqa: E402
from toon_director import Cam, Director, Shot  # noqa: E402
from toon_fx import (K, bump_stars, callout, exclaim, look, rain_overlay, sparkle,  # noqa: E402
                     warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(EP_DIR, hook_text="WHY TOM ALWAYS MISSED?", slug="why_tom_always_missed")
w, we = D.w, D.we
DUR = D.duration

tom, jerry, owner = Tom(), Jerry(), OwnerLegs()


def floor_prop(draw_fn, x, y, s=1.0, t_from=-1e9, t_until=1e9):
    def fn(ctx, t):
        if t_from <= t < t_until:
            ctx.save()
            ctx.translate(x, y)
            draw_fn(ctx, s)
            ctx.restore()
    return fn


TOM_ST = dict(s=0.92, sit=0.0, legs_hidden=False)
TOM_SIT = dict(s=0.92, sit=1.0, legs_hidden=False)
JER_ST = dict(s=0.95, sit=0.0, legs_hidden=False)
L_TO_R = look(0.4, 0.8)
R_TO_L = look(-0.4, -0.8)

shots = []

# ---------------------------------------------------------------------------
# S1 HOOK (w0-12): Tom chases Jerry across the sunny kitchen and misses by an inch
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(13, -0.05)
tk = [
    K(0, "chase", "determined", x=240, y=1440, **TOM_ST, **L_TO_R),
    K(w(3), "chase", "determined", dur=1.4, gait="walk", ease="linear", x=540, walk_steps=5),
    K(w(8), "chase", "happy", dur=0.5, x=640, lean=24),
    K(w(9), "trip_miss", "shock", dur=0.14, ease="cubic", x=760, y=1450),
    K(w(11), "bonk_sit", "lost", dur=0.22, x=780, y=1460, bump=0.0),
]
jk = [
    K(0, "run_cheese", "happy", x=620, y=1420, **JER_ST, **L_TO_R),
    K(w(3), "run_cheese", "laugh", dur=1.4, gait="walk", ease="linear", x=870, walk_steps=6),
    K(w(9), "taunt", "taunt", dur=0.14, ease="back", x=910, y=1420, **R_TO_L),
]
shots.append(Shot("s01_hook", t0, t1, tod="day", set="kitchen",
                  cams=[Cam(0, 1.32, 540, 1180), Cam(1.6, 1.0, 540, 1150), Cam(t1, 1.06, 560, 1160)],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  overlays=[warm_sun(0.24)], shakes=[(w(9, 0.06), 12)], trans_in=None))
D.sfx += [{"time": w(3), "type": "whoosh", "gain": 0.45}, {"time": w(9, 0.05), "type": "thump", "gain": 0.78}]

# ---------------------------------------------------------------------------
# S2 TRAP + BROOM + WALL CRASH (w13-26)
# ---------------------------------------------------------------------------
t0, t1 = w(13, -0.05), w(27, -0.05)
T_TRAP_DOWN = w(17, 0.15)
tk = [
    K(t0, "set_trap", "determined", x=410, y=1450, **TOM_ST, **L_TO_R),
    K(T_TRAP_DOWN, "stand", "smile", dur=0.16, prop_r=None, **L_TO_R),
    K(w(18), "swing_broom", "determined", dur=0.14, ease="back", x=440, y=1450, **L_TO_R),
    K(w(20), "slam_broom", "determined", dur=0.09, ease="cubic", x=540, y=1450),
    K(w(22), "chase", "determined", dur=0.85, gait="walk", ease="linear", x=760, y=1450, prop_r=None, walk_steps=4),
    K(w(25), "bonk_sit", "lost", dur=0.12, ease="cubic", x=740, y=1460, bump=1.0, **R_TO_L),
]
jk = [
    K(t0, "stand", "surprised", x=790, y=1425, **JER_ST, **R_TO_L),
    K(w(17), "shock", "nervous", dur=0.12, pupil_x=-0.7, pupil_y=0.4),
    K(w(20, 0.15), "run_away", "laugh", dur=0.55, gait="walk", ease="linear", x=250, y=1425, **L_TO_R, walk_steps=4),
    K(w(25), "stand", "laugh", dur=0.15, x=250, y=1425, **L_TO_R),
]
shots.append(Shot("s02_trap_crash", t0, t1, tod="day", set="kitchen",
                  cams=[Cam(t0, 1.08, 520, 1180), Cam(w(22), 1.12, 580, 1160), Cam(w(25), 1.26, 620, 1160, "cubic")],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  props=[(1, floor_prop(draw_mousetrap, 540, 1455, 1.15, t_from=T_TRAP_DOWN)),
                         (4, bump_stars(740, 880, w(25, 0.05), 1.8))],
                  overlays=[warm_sun(0.24)], screen_fx=[callout("BONK!", 660, 680, w(25, 0.04), 1.1, 8)],
                  shakes=[(w(20, 0.04), 10), (w(25, 0.04), 18)], trans_in="tear_slide_lr"))
D.sfx += [{"time": T_TRAP_DOWN, "type": "pop", "gain": 0.45}, {"time": w(20, 0.02), "type": "whoosh", "gain": 0.55},
          {"time": w(25, 0.03), "type": "thump", "gain": 0.9}]

# ---------------------------------------------------------------------------
# S3 JERRY TAUNTS & RUNS TO HOLE -> TOM RUBS HEAD & SMILES (w27-48)
# ---------------------------------------------------------------------------
t0, t1 = w(27, -0.05), w(49, -0.08)
T_GRAB_CHEESE = w(28, 0.05)
tk = [
    K(t0, "bonk_sit", "lost", x=750, y=1460, **TOM_SIT, bump=1.0, **R_TO_L),
    K(w(31), None, "nervous", dur=0.16, **R_TO_L),
    K(w(41), "rub_head", "sad", dur=0.22, bump=1.0, **R_TO_L),
    K(w(45), None, "neutral", dur=0.2, bump=1.0, pupil_x=-0.7, pupil_y=0.1),
    K(w(47), "rub_head", "sad_smile", dur=0.35, bump=1.0, blush=0.25, shine=0.6, **R_TO_L),
]
jk = [
    K(t0, "stand", "happy", x=370, y=1420, **JER_ST, **L_TO_R),
    K(T_GRAB_CHEESE, "hold_cheese", "happy", dur=0.15, ease="back", x=430, y=1420),
    K(w(31), "taunt", "taunt", dur=0.14, ease="back", x=460, y=1420, **L_TO_R),
    K(w(36), "run_cheese", "laugh", dur=0.95, gait="walk", ease="linear", x=155, y=1115, s=0.72, walk_steps=5, **R_TO_L),
    K(w(40, 0.1), "stand", "happy", dur=0.1, alpha=0.0),
]
shots.append(Shot("s03_taunt_smile", t0, t1, tod="day", set="kitchen",
                  cams=[Cam(t0, 1.08, 540, 1180), Cam(w(31), 1.18, 490, 1190),
                        Cam(w(41, -0.01), 1.06, 540, 1180, "linear"), Cam(w(41), 1.48, 720, 1140, "linear"),
                        Cam(t1, 1.66, 740, 1110)],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  props=[(1, floor_prop(draw_cheese, 430, 1410, 1.25, t_until=T_GRAB_CHEESE)),
                         (4, bump_stars(750, 885, t0, 1.4))],
                  overlays=[warm_sun(0.24)], trans_in=None))
D.sfx += [{"time": T_GRAB_CHEESE, "type": "pop", "gain": 0.4}, {"time": w(31), "type": "pop", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S4 RAINY NIGHT: Jerry peeks out & sees Tom crying by the window (w49-64)
# ---------------------------------------------------------------------------
t0, t1 = w(49, -0.08), w(65, -0.08)
tk = [
    K(t0, "window_cry", "cry", x=720, y=1460, **TOM_SIT, tears=0.85, head_turn=-0.15, pupil_x=-0.3, pupil_y=-0.3),
    K(w(60), "wipe_tears", "wail", dur=0.22, tears=1.0),
    K(w(63), "window_cry", "cry", dur=0.25, tears=1.0),
]
jk = [
    K(t0, "peek", "neutral", x=160, y=1120, s=0.72, sit=0.0, legs_hidden=False, alpha=0.0, **L_TO_R),
    K(w(53), "peek", "neutral", dur=0.2, alpha=1.0, x=175, y=1135, s=0.78),
    K(w(54), "stand", "neutral", dur=1.05, gait="walk", ease="linear", x=340, y=1425, s=0.95, walk_steps=4, **L_TO_R),
    K(w(59), "shock", "shock", dur=0.12, ease="back", **L_TO_R),
    K(w(62), "stand", "teary", dur=0.25, **L_TO_R),
]
shots.append(Shot("s04_rainy_night", t0, t1, tod="night", set="kitchen", set_kw=dict(rain=True),
                  cams=[Cam(t0, 1.04, 540, 1180), Cam(w(54), 1.1, 480, 1200), Cam(w(59), 1.28, 560, 1180),
                        Cam(t1, 1.62, 700, 1120)],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  props=[(1, floor_prop(draw_suitcase, 890, 1410, 1.05))],
                  overlays=[rain_overlay(0.32)], trans_in="tear_slide_rl"))
D.sfx += [{"time": w(59), "type": "pop", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S5 FLASHBACK: Owner's warning pointing to the rainy door (w65-80)
# ---------------------------------------------------------------------------
t0, t1 = w(65, -0.08), w(81, -0.08)
ok = [
    K(t0, "stand", x=220, y=1480, s=1.05),
    K(w(70), "scold_point", dur=0.18, ease="back"),
    K(w(75), "point_door", dur=0.22),
    K(w(78), "scold_point", dur=0.18),
]
tk = [
    K(t0, "stand", "nervous", x=680, y=1460, **TOM_ST, **R_TO_L),
    K(w(70), "shock_up", "shock", dur=0.14, ease="back", **R_TO_L),
    K(w(75), "stand", "sad", dur=0.22, head_tilt=8, **R_TO_L),
    K(w(78), "window_cry", "teary", dur=0.26, x=680, y=1470, tears=0.5, **R_TO_L),
]
shots.append(Shot("s05_flash_warning", t0, t1, tod="day", set="kitchen", set_kw=dict(rain=True, door_open=True),
                  flashback=0.82,
                  cams=[Cam(t0, 1.06, 540, 1160), Cam(w(74), 1.2, 580, 1150), Cam(t1, 1.32, 620, 1140)],
                  actors=[ActorTrack(owner, ok, z=1, seed=5), ActorTrack(tom, tk, z=2, seed=3)],
                  props=[(1, floor_prop(draw_suitcase, 880, 1415, 1.0))],
                  overlays=[rain_overlay(0.28)], trans_in="iris_portal", trans_dur=0.5))
D.sfx += [{"time": t0, "type": "boom", "gain": 0.45}, {"time": w(70), "type": "thump", "gain": 0.5}]

# ---------------------------------------------------------------------------
# S6 FLASHBACK: If he caught Jerry -> thrown in rain -> tripped on purpose (w81-97)
# ---------------------------------------------------------------------------
t0, t1 = w(81, -0.08), w(98, -0.08)
tk = [
    K(t0, "chase", "determined", x=340, y=1445, **TOM_ST, **L_TO_R),
    K(w(84), "chase", "surprised", dur=0.35, x=560, y=1445, **L_TO_R),
    K(w(88), "stand", "sad", dur=0.25, x=560, y=1445, head_turn=0.45, pupil_x=0.85, pupil_y=-0.2),
    K(w(91), None, "teary", dur=0.25, tears=0.4),
    K(w(95), "trip_miss", "sad_smile", dur=0.14, ease="cubic", x=590, y=1455, tears=0.0, **L_TO_R),
]
jk = [
    K(t0, "run_away", "nervous", x=690, y=1425, **JER_ST, **R_TO_L),
    K(w(84), "shock", "shock", dur=0.12, x=720, y=1425, **R_TO_L),
    K(w(95), "run_away", "happy", dur=0.7, gait="walk", ease="linear", x=960, y=1425, **L_TO_R, walk_steps=4),
]
shots.append(Shot("s06_flash_purpose", t0, t1, tod="day", set="kitchen", set_kw=dict(rain=True, door_open=True),
                  flashback=0.82,
                  cams=[Cam(t0, 1.12, 560, 1170), Cam(w(88), 1.32, 620, 1150), Cam(w(95), 1.12, 580, 1170)],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  overlays=[rain_overlay(0.22)], trans_in=None))
D.sfx += [{"time": w(95), "type": "whoosh", "gain": 0.55}, {"time": w(96), "type": "thump", "gain": 0.55}]

# ---------------------------------------------------------------------------
# S7 PRESENT NIGHT: Jerry froze -> realized Tom was keeping them both safe (w98-107)
# ---------------------------------------------------------------------------
t0, t1 = w(98, -0.08), w(108, -0.08)
tk = [
    K(t0, "window_cry", "cry", x=760, y=1460, **TOM_SIT, tears=1.0, head_turn=-0.15),
]
jk = [
    K(t0, "shock", "shock", x=370, y=1430, **JER_ST, **L_TO_R),
    K(w(101), "stand", "teary", dur=0.25, **L_TO_R),
    K(w(104), "stand", "cry", dur=0.6, tears=0.8, **L_TO_R),
]
shots.append(Shot("s07_jerry_froze", t0, t1, tod="night", set="kitchen", set_kw=dict(rain=True),
                  cams=[Cam(t0, 1.18, 520, 1220), Cam(w(101), 1.45, 420, 1270), Cam(t1, 1.95, 380, 1300)],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  props=[(1, floor_prop(draw_suitcase, 910, 1410, 1.0))],
                  overlays=[rain_overlay(0.30), exclaim(370, 1120, w(99), 0.9, 0.9)],
                  shakes=[(w(99), 10)], trans_in="split", trans_dur=0.5))
D.sfx += [{"time": w(99), "type": "boom", "gain": 0.72}, {"time": w(103), "type": "heartbeat", "gain": 0.62}]

# ---------------------------------------------------------------------------
# S8 NEXT MORNING: Jerry marches out, taps Tom's nose & runs -> Tom wipes eyes & chases! (w108-135)
# ---------------------------------------------------------------------------
t0, t1 = w(108, -0.08), DUR + 0.1
tk = [
    K(t0, "window_cry", "sad", x=740, y=1460, **TOM_SIT, tears=0.35, lean=-14, head_tilt=-8, **R_TO_L),
    K(w(117), "window_cry", "shock", dur=0.1, ease="back", tears=0.2, lean=-14, head_tilt=-10, **R_TO_L),
    K(w(120), "sit", "teary", dur=0.22, shine=1.0, lean=0, head_tilt=0, **R_TO_L),
    K(w(123), "wipe_tears", "joy_closed", dur=0.24, blush=0.65, tears=0.0, **R_TO_L),
    K(w(126, 0.1), "chase", "laugh", dur=0.18, ease="back", x=740, y=1450, sit=0.0, flip=True, **L_TO_R),
    K(w(127), "chase", "laugh", dur=1.4, gait="walk", ease="linear", x=590, y=1450, flip=True, walk_steps=5),
    K(w(132), "chase", "happy", dur=1.5, gait="walk", ease="linear", x=480, y=1450, flip=True, walk_steps=4),
]
jk = [
    K(t0, "stand", "determined", x=180, y=1425, **JER_ST, **L_TO_R),
    K(w(111), "stand", "determined", dur=1.5, gait="walk", ease="linear", x=580, y=1425, walk_steps=6, **L_TO_R),
    K(w(117), "tap_nose", "sad_smile", dur=0.12, ease="back", x=565, y=1355, blush=0.45, **L_TO_R),
    K(w(120), "stand", "happy", dur=0.14, x=560, y=1425, **L_TO_R),
    K(w(121), "run_away", "laugh", dur=1.0, gait="walk", ease="linear", x=280, y=1425, flip=True, walk_steps=5),
    K(w(127), "run_cheese", "laugh", dur=1.6, gait="walk", ease="linear", x=175, y=1425, flip=True, walk_steps=5),
]
shots.append(Shot("s08_next_morning", t0, t1, tod="sunset", set="kitchen",
                  cams=[Cam(t0, 1.06, 540, 1170), Cam(w(116), 1.34, 620, 1180),
                        Cam(w(123), 1.48, 700, 1140), Cam(w(127), 1.06, 540, 1160), Cam(t1, 1.0, 540, 1150)],
                  actors=[ActorTrack(tom, tk, z=2, seed=3), ActorTrack(jerry, jk, z=3, seed=7)],
                  props=[(4, sparkle(650, 1080, w(117, 0.05), 30)), (4, sparkle(720, 960, w(124), 28))],
                  overlays=[warm_sun(0.32)], trans_in="tear_slide_lr"))
D.sfx += [{"time": w(117), "type": "pop", "gain": 0.55}, {"time": w(117, 0.05), "type": "chime", "gain": 0.65},
          {"time": w(127), "type": "whoosh", "gain": 0.5}]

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
