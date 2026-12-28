#!/usr/bin/env python3
"""
Episode 008 — "Why Mr. Bean Was Always Alone" (v2 toon engine remake).

Word-synced hold-and-snap acting around ONE hero prop (the birthday cake + Teddy) across two
recurring sets: Mr. Bean's London flat (sunset <-> dark night) and the London cobblestone street.
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import MrBean, Teddy, draw_cake, draw_card, draw_chabudai, draw_plate  # noqa: E402
from toon_director import Cam, Director, Shot  # noqa: E402
from toon_fx import (K, callout, candle_glow, light_beam, look, sparkle, warm_sun)  # noqa: E402
from toon_rig import ActorTrack  # noqa: E402

D = Director(EP_DIR, hook_text="WHY WAS MR. BEAN ALWAYS ALONE?", slug="why_mr_bean_set_two_plates")
w, we = D.w, D.we
DUR = D.duration

bean, teddy = MrBean(), Teddy()
TABLE = (540, 1410)


def birthday_table(lit=True, show_slice_on_r=False, slice_from=-1e9, show_two_plates=True):
    def fn(ctx, t):
        ctx.save()
        ctx.translate(*TABLE)
        draw_chabudai(ctx, 1.05)
        if show_two_plates:
            ctx.save()
            ctx.translate(-155, -8)
            draw_plate(ctx, 0.68)
            ctx.restore()
            ctx.save()
            ctx.translate(155, -8)
            draw_plate(ctx, 0.68)
            if show_slice_on_r and t >= slice_from:
                ctx.translate(0, -14)
                draw_cake(ctx, 0.95, sliced=True)
            ctx.restore()
        ctx.translate(0, -24)
        draw_cake(ctx, 1.15, lit=lit)
        ctx.restore()
    return fn


def floor_card(x, y, t_from=-1e9, t_until=1e9):
    def fn(ctx, t):
        if t_from <= t < t_until:
            ctx.save()
            ctx.translate(x, y)
            draw_card(ctx, 1.2, open_card=False)
            ctx.restore()
    return fn


SEAT_L = dict(x=305, y=1550, s=0.92, sit=1.0, legs_hidden=True, puff=0.0)
STAND = dict(s=0.88, sit=0.0, legs_hidden=False, puff=0.0)
TED_CHAIR = dict(x=790, y=1368, s=1.22)
LOOK_R = look(0.35, 0.72, 0.05)
LOOK_CAKE = look(0.28, 0.58, 0.45)

shots = []

# ---------------------------------------------------------------------------
# S1 HOOK (w0-13): Every birthday Mr. Bean set two plates... though he lived alone
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(14, -0.05)
bk = [
    K(0, "sit_table", "happy", **SEAT_L, **LOOK_R),
    K(w(4), "slice_pose", "smile", dur=0.18, **LOOK_CAKE),
    K(w(6), "sit_table", "happy", dur=0.18, **LOOK_R),
    K(w(10), "sit_table", "sad_smile", dur=0.3, head_tilt=5, **LOOK_R),
]
tk = [K(0, "sit", **TED_CHAIR)]
shots.append(Shot("s01_hook", t0, t1, tod="sunset", set="bean_flat",
                  cams=[Cam(0, 1.32, 540, 1180), Cam(1.8, 1.0, 540, 1150), Cam(t1, 1.06, 540, 1160)],
                  actors=[ActorTrack(bean, bk, z=1, seed=3), ActorTrack(teddy, tk, z=2, seed=5)],
                  props=[(4, birthday_table(lit=True))],
                  overlays=[warm_sun(0.24), candle_glow(540, 1300, strength=0.45)], trans_in=None))
D.sfx += [{"time": w(4), "type": "pop", "gain": 0.35}]

# ---------------------------------------------------------------------------
# S2 SLICED CAKE & SLID BIGGER SLICE TO TEDDY (w14-30)
# ---------------------------------------------------------------------------
t0, t1 = w(14, -0.05), w(31, -0.05)
T_SLIDE_DONE = w(27)
bk = [
    K(t0, "slice_pose", "smile", **SEAT_L, **LOOK_CAKE),
    K(w(18), "slice_pose", "happy", dur=0.14, lean=8, **LOOK_CAKE),
    K(w(23), "slide_cake", "smile", dur=0.22, ease="cubic", **LOOK_R),
    K(T_SLIDE_DONE, "sit_table", "joy_closed", dur=0.22, blush=0.45, prop_r=None, **LOOK_R),
]
tk = [K(t0, "sit", **TED_CHAIR)]
shots.append(Shot("s02_cake", t0, t1, tod="sunset", set="bean_flat",
                  cams=[Cam(t0, 1.12, 540, 1180), Cam(w(23), 1.24, 560, 1190), Cam(t1, 1.32, 600, 1190)],
                  actors=[ActorTrack(bean, bk, z=1, seed=3), ActorTrack(teddy, tk, z=2, seed=5)],
                  props=[(4, birthday_table(lit=True, show_slice_on_r=True, slice_from=T_SLIDE_DONE)),
                         (5, sparkle(790, 1155, w(29), 28))],
                  overlays=[warm_sun(0.24), candle_glow(540, 1300, strength=0.45)], trans_in=None))
D.sfx += [{"time": w(18), "type": "paper_rustle", "gain": 0.45}, {"time": w(23), "type": "whoosh", "gain": 0.4},
          {"time": w(29), "type": "chime", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S3 SLIPPED A CARD UNDER HIS OWN DOOR & GASPED IN SURPRISE (w31-45)
# ---------------------------------------------------------------------------
t0, t1 = w(31, -0.05), w(46, -0.05)
T_DROP_CARD = w(37)
T_PICK_CARD = w(40)
bk = [
    K(t0, "slip_card", "smile", x=640, y=1480, **STAND, **LOOK_R),
    K(w(35), "slip_card", "happy", dur=0.16, x=680, y=1480, lean=18, **LOOK_R),
    K(T_DROP_CARD, "stand", "smile", dur=0.16, x=560, y=1480, prop_r=None, **LOOK_R),
    K(w(39), "stand", "surprised", dur=0.14, x=600, y=1480, lean=14, pupil_x=0.6, pupil_y=0.6),
    K(w(42), "open_card", "gasp", dur=0.14, ease="back", x=560, y=1480, head_turn=0.0, pupil_x=0.0, pupil_y=0.1),
    K(w(44), "open_card", "laugh", dur=0.18, x=560, y=1480, blush=0.45),
]
shots.append(Shot("s03_card", t0, t1, tod="sunset", set="bean_flat",
                  cams=[Cam(t0, 1.14, 660, 1120), Cam(w(39), 1.24, 620, 1120), Cam(w(43), 1.44, 560, 1080, "cubic")],
                  actors=[ActorTrack(bean, bk, z=2, seed=3)],
                  props=[(1, floor_card(870, 1140, t_from=T_DROP_CARD + 0.14, t_until=T_PICK_CARD)),
                         (4, sparkle(560, 960, w(44), 28))],
                  overlays=[warm_sun(0.24)],
                  screen_fx=[callout("OH!!", 360, 680, w(43, 0.04), 1.1, -8)],
                  trans_in="tear_slide_lr"))
D.sfx += [{"time": T_DROP_CARD, "type": "paper_rustle", "gain": 0.65}, {"time": w(43), "type": "pop", "gain": 0.6}]

# ---------------------------------------------------------------------------
# S4A CHEERED & BLEW OUT THE CANDLE (w46-51) -> S4B ROOM GOES DARK! (w51-64)
# ---------------------------------------------------------------------------
T_OUT = w(51, 0.25)
bk_a = [
    K(w(46, -0.05), "cheer", "laugh", **SEAT_L, blush=0.4, **LOOK_R),
    K(w(48), "blow_candle", "blow", dur=0.18, ease="cubic", **LOOK_CAKE),
]
tk_a = [K(w(46, -0.05), "sit", **TED_CHAIR)]
shots.append(Shot("s04a_blow", w(46, -0.05), T_OUT, tod="sunset", set="bean_flat",
                  cams=[Cam(w(46, -0.05), 1.06, 540, 1160), Cam(T_OUT, 1.24, 520, 1170)],
                  actors=[ActorTrack(bean, bk_a, z=1, seed=3), ActorTrack(teddy, tk_a, z=2, seed=5)],
                  props=[(4, birthday_table(lit=True))],
                  overlays=[warm_sun(0.22), candle_glow(540, 1300, strength=0.48)], trans_in="tear_slide_rl"))
D.sfx += [{"time": w(47), "type": "pop", "gain": 0.45}, {"time": w(49), "type": "whoosh", "gain": 0.55}]

bk_b = [
    K(T_OUT, "sit_table", "neutral", **SEAT_L, **LOOK_CAKE),
    K(w(53), "slump_dark", "sad", dur=0.35, head_turn=0.15, pupil_x=0.3, pupil_y=0.5),
    K(w(58), "slump_dark", "teary", dur=0.35, head_tilt=-4, head_turn=0.2, pupil_x=0.3, pupil_y=-0.6),
    K(w(62), "slump_dark", "sad", dur=0.35, head_tilt=-6, pupil_y=-0.7, shine=0.9),
]
tk_b = [K(T_OUT, "slump", **TED_CHAIR)]
shots.append(Shot("s04b_dark_pivot", T_OUT, w(65, -0.05), tod="night", set="bean_flat",
                  cams=[Cam(T_OUT, 1.24, 520, 1170), Cam(w(57), 1.38, 420, 1160),
                        Cam(w(65, -0.05), 1.82, 330, 1130)],
                  actors=[ActorTrack(bean, bk_b, z=1, seed=3), ActorTrack(teddy, tk_b, z=2, seed=5)],
                  props=[(4, birthday_table(lit=False))], trans_in=None))
D.sfx += [{"time": w(58), "type": "boom", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S5 LONDON STREET FLASHBACK: Beam of light drops him onto empty street (w65-81)
# ---------------------------------------------------------------------------
t0, t1 = w(65, -0.05), w(82, -0.05)
T_DROP = w(76)
bk = [
    K(t0, "drop_sit", "shock", x=540, y=540, s=0.86, sit=1.0, legs_hidden=False, alpha=0.0),
    K(T_DROP, "drop_sit", "shock", dur=0.05, alpha=1.0, x=540, y=720),
    K(T_DROP + 0.05, "drop_sit", "shock", dur=0.32, ease="cubic", x=540, y=1510),
    K(w(78), "drop_sit", "nervous", dur=0.22, head_turn=-0.55, pupil_x=-0.8),
    K(w(80), "drop_sit", "sad", dur=0.24, head_turn=0.5, pupil_x=0.8),
]
tk = [K(t0, "gutter", x=840, y=1260, s=0.86)]
shots.append(Shot("s05_beam", t0, t1, tod="night", set="london_street",
                  cams=[Cam(t0, 1.0, 540, 960), Cam(T_DROP, 1.0, 540, 1020), Cam(t1, 1.15, 540, 1180)],
                  actors=[ActorTrack(teddy, tk, z=1, seed=5), ActorTrack(bean, bk, z=2, seed=3)],
                  overlays=[light_beam(540, 110, 380, t_on=w(66), t_off=t1 + 0.4)],
                  shakes=[(T_DROP + 0.35, 14)], trans_in="iris_portal", trans_dur=0.5))
D.sfx += [{"time": w(66), "type": "chime", "gain": 0.5}, {"time": T_DROP + 0.35, "type": "thump", "gain": 0.85}]

# ---------------------------------------------------------------------------
# S6 NOBODY WAITED -> SPOTS WORN-OUT TEDDY BY THE TRASH BIN (w82-100)
# ---------------------------------------------------------------------------
t0, t1 = w(82, -0.05), w(101, -0.08)
T_PICK_TEDDY = w(99, 0.2)
bk = [
    K(t0, "stand", "sad", x=410, y=1500, **STAND, head_turn=-0.4, pupil_x=-0.7),
    K(w(83), "stand", "sad", dur=1.6, gait="walk", ease="linear", x=560, y=1500, walk_steps=4, head_turn=-0.3),
    K(w(87), "stand", "teary", dur=0.3, x=560, y=1500, head_turn=0.4, pupil_x=0.8, tears=0.45),
    K(w(91), "stand", "surprised", dur=0.18, x=620, y=1500, head_turn=0.5, pupil_x=0.8, pupil_y=0.5, tears=0.25),
    K(w(95), "kneel_reach", "sad_smile", dur=0.26, x=640, y=1480, sit=1.0, **LOOK_R),
    K(T_PICK_TEDDY, "hug_teddy_stand", "sad_smile", dur=0.25, x=640, y=1500, sit=0.0, shine=1.0, blush=0.3),
]
tk = [
    K(t0, "gutter", x=815, y=1285, s=0.9, alpha=1.0),
    K(T_PICK_TEDDY, "gutter", dur=0.05, alpha=0.0),
]
shots.append(Shot("s06_find_teddy", t0, t1, tod="night", set="london_street",
                  cams=[Cam(t0, 1.12, 540, 1180), Cam(w(91), 1.32, 690, 1180), Cam(t1, 1.46, 680, 1160)],
                  actors=[ActorTrack(teddy, tk, z=1, seed=5), ActorTrack(bean, bk, z=2, seed=3)],
                  props=[(4, sparkle(815, 1180, w(95), 26))], trans_in=None))
D.sfx += [{"time": w(95), "type": "chime", "gain": 0.45}]

# ---------------------------------------------------------------------------
# S7 PRESENT DARK FLAT: Bean froze hugging Teddy tight (w101-115)
# ---------------------------------------------------------------------------
t0, t1 = w(101, -0.08), w(116, -0.08)
bk = [
    K(t0, "hug_teddy", "cry", **SEAT_L, tears=0.75, sob=0.3, head_turn=0.1),
    K(w(104), "hug_teddy", "cry", dur=0.3, tears=1.0, sob=0.5),
    K(w(111), "hug_teddy", "sad_smile", dur=0.45, tears=0.35, sob=0.0, shine=1.0, head_tilt=-4),
]
shots.append(Shot("s07_hug_teddy", t0, t1, tod="night", set="bean_flat",
                  cams=[Cam(t0, 1.24, 460, 1180), Cam(w(106), 1.65, 340, 1160), Cam(t1, 1.88, 320, 1140)],
                  actors=[ActorTrack(bean, bk, z=1, seed=3)],
                  props=[(4, birthday_table(lit=False))],
                  trans_in="split", trans_dur=0.5))
D.sfx += [{"time": w(102), "type": "boom", "gain": 0.65}, {"time": w(106), "type": "heartbeat", "gain": 0.58}]

# ---------------------------------------------------------------------------
# S8A RELIGHT CANDLE (w116-121) -> S8B WARM GOLDEN TOAST & TWO PLATES! (w121-end)
# ---------------------------------------------------------------------------
T_LIT = w(121, 0.12)
bk_a = [
    K(w(116, -0.08), "light_match", "smile", **SEAT_L, **LOOK_CAKE),
    K(w(119), "light_match", "happy", dur=0.16, lean=16, **LOOK_CAKE),
]
tk_a = [K(w(116, -0.08), "slump", **TED_CHAIR)]
shots.append(Shot("s08a_relight", w(116, -0.08), T_LIT, tod="night", set="bean_flat",
                  cams=[Cam(w(116, -0.08), 1.38, 460, 1180), Cam(T_LIT, 1.32, 500, 1180)],
                  actors=[ActorTrack(bean, bk_a, z=1, seed=3), ActorTrack(teddy, tk_a, z=2, seed=5)],
                  props=[(4, birthday_table(lit=False))],
                  overlays=[candle_glow(455, 1295, strength=0.32)], trans_in=None))
D.sfx += [{"time": w(118), "type": "paper_rustle", "gain": 0.6}]

bk_b = [
    K(T_LIT, "sit_table", "happy", **SEAT_L, **LOOK_R),
    K(w(122), "sit_table", "happy", dur=0.2, **LOOK_R),
    K(w(127), "toast", "laugh", dur=0.18, ease="back", blush=0.6, **LOOK_R),
    K(w(134), "slide_cake", "joy_closed", dur=0.25, blush=0.5, **LOOK_R),
    K(w(138), "cheer", "laugh", dur=0.2, ease="back", prop_r=None, blush=0.55, **LOOK_R),
]
tk_b = [
    K(T_LIT, "slump", **TED_CHAIR),
    K(w(122), "sit", dur=0.2, ease="back"),
    K(w(127), "toast", dur=0.18, ease="back"),
    K(w(135), "sit", dur=0.2),
]
shots.append(Shot("s08b_golden_toast", T_LIT, DUR + 0.1, tod="sunset", set="bean_flat",
                  cams=[Cam(T_LIT, 1.32, 540, 1170), Cam(w(127), 1.38, 560, 1170), Cam(DUR, 1.0, 540, 1150)],
                  actors=[ActorTrack(bean, bk_b, z=1, seed=3), ActorTrack(teddy, tk_b, z=2, seed=5)],
                  props=[(4, birthday_table(lit=True, show_slice_on_r=True)),
                         (5, sparkle(540, 1260, T_LIT, 32)),
                         (5, sparkle(610, 1170, w(127, 0.1), 32))],
                  overlays=[warm_sun(0.32), candle_glow(540, 1300, strength=0.54)], trans_in=None))
D.sfx += [{"time": T_LIT, "type": "chime", "gain": 0.68}, {"time": w(127, 0.08), "type": "pop", "gain": 0.5},
          {"time": w(127, 0.12), "type": "chime", "gain": 0.65}]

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
