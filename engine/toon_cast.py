#!/usr/bin/env python3
"""
toon_cast.py — On-model vector cutout characters + props for the toon_rig engine.

Characters are drawn procedurally (no generated sprites), so every joint, eye, brow, mouth,
tear and prop is animatable per word. Local coords: origin = ground point between the feet,
y grows DOWN (negative = up). Scale 1.0 => Doraemon ~565 px tall, Nobita ~690 px tall.

Add a new character by subclassing Biped and filling: palette, geometry, defaults,
poses, exprs, draw_torso/draw_head/draw_legs/draw_hand.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Optional, Tuple

from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, ik_two_bone,
                      limb_dir, line, mix, smooth_path, stroke, sweat_drop, tear_stream, teardrop, tube)

# ---------------------------------------------------------------------------
# shared expression vocabulary (characters can override)
# ---------------------------------------------------------------------------
BASE_EXPRS: Dict[str, Dict[str, Any]] = {
    "neutral":   dict(eyes="open", mouth="neutral", brow=0.0, lid=0.0, pupil_s=1.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "smile":     dict(eyes="open", mouth="smile_closed", brow=0.0, lid=0.0, pupil_s=1.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "happy":     dict(eyes="open", mouth="smile", brow=-0.1, lid=0.0, pupil_s=1.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "laugh":     dict(eyes="happy", mouth="grin", brow=0.0, lid=0.0, tears=0.0, blush=0.25, sweat=0.0, shine=0.0, sob=0.0),
    "joy_closed": dict(eyes="happy", mouth="smile", brow=0.0, lid=0.0, tears=0.0, blush=0.35, sweat=0.0, shine=0.0, sob=0.0),
    "shy":       dict(eyes="happy", mouth="smile_closed", brow=0.3, lid=0.0, tears=0.0, blush=0.8, sweat=0.0, shine=0.0, sob=0.0),
    "sad":       dict(eyes="open", mouth="frown", brow=0.85, lid=0.35, pupil_s=1.0, pupil_y=0.35, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "sad_smile": dict(eyes="open", mouth="smile_closed", brow=0.7, lid=0.3, pupil_y=0.25, tears=0.0, blush=0.15, sweat=0.0, shine=0.4, sob=0.0),
    "teary":     dict(eyes="open", mouth="wavy", brow=0.9, lid=0.3, pupil_s=1.25, pupil_y=0.1, tears=0.0, blush=0.0, sweat=0.0, shine=1.0, sob=0.0),
    "cry":       dict(eyes="open", mouth="wavy", brow=1.0, lid=0.4, pupil_s=1.0, pupil_y=0.2, tears=1.0, blush=0.0, sweat=0.0, shine=0.6, sob=0.6),
    "wail":      dict(eyes="sad_closed", mouth="cry", brow=1.0, lid=0.0, tears=1.0, blush=0.0, sweat=0.0, shine=0.0, sob=1.0),
    "shock":     dict(eyes="open", mouth="o", brow=0.4, lid=0.0, pupil_s=0.55, pupil_x=0.0, pupil_y=0.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "surprised": dict(eyes="open", mouth="o", brow=-0.2, lid=0.0, pupil_s=0.85, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "nervous":   dict(eyes="open", mouth="wavy", brow=0.6, lid=0.0, pupil_s=0.8, tears=0.0, blush=0.0, sweat=1.0, shine=0.0, sob=0.0),
    "determined": dict(eyes="open", mouth="grin", brow=-0.8, lid=0.25, pupil_s=1.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "eat":       dict(eyes="happy", mouth="chomp", brow=0.0, lid=0.0, tears=0.0, blush=0.45, sweat=0.0, shine=0.0, sob=0.0),
    "sleep":     dict(eyes="sleep", mouth="smile_closed", brow=0.0, lid=0.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0),
    "talk_soft": dict(eyes="open", mouth="smile_closed", brow=0.35, lid=0.15, pupil_s=1.0, tears=0.0, blush=0.2, sweat=0.0, shine=0.3, sob=0.0),
    "lost":      dict(eyes="open", mouth="wavy", brow=0.9, lid=0.45, pupil_s=0.8, pupil_y=0.3, tears=0.0, blush=0.0, sweat=1.0, shine=0.0, sob=0.0),
}

BASE_DEFAULTS: Dict[str, Any] = dict(
    x=540.0, y=1500.0, s=1.0, flip=False, alpha=1.0,
    lean=0.0, bob=0.0, sit=0.0, lie=0.0, legs_hidden=False,
    head_tilt=0.0, head_turn=0.0, head_dy=0.0,
    arm_l_sh=8.0, arm_l_el=-6.0, arm_r_sh=8.0, arm_r_el=-6.0,
    arm_l_tgt=None, arm_r_tgt=None, arm_l_back=False, arm_r_back=False,
    hand_l="open", hand_r="open",
    leg_l_hip=4.0, leg_l_knee=0.0, leg_r_hip=4.0, leg_r_knee=0.0,
    eyes="open", eye_open=1.0, pupil_x=0.0, pupil_y=0.0, pupil_s=1.0, lid=0.0, brow=0.0,
    mouth="neutral", talk=0.0, tears=0.0, blush=0.0, sweat=0.0, shine=0.0, sob=0.0,
    prop_l=None, prop_r=None, prop_l_rot=0.0, prop_r_rot=0.0, prop_mid=None, prop_mid_rot=0.0,
    zzz=0.0, can_blink=True,
)


# ---------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------
def draw_dorayaki(ctx, s: float = 1.0, half: bool = False, bite: bool = False):
    ctx.save()
    ctx.scale(s, s)
    brown, rim, anko = hexc("#B4652A"), hexc("#E8AE63"), hexc("#5A2318")
    if not half:
        # two golden pancakes, side/top 3/4 view
        ellipse(ctx, 0, 6, 42, 15)
        fill_ink(ctx, rim, lw=3.0)
        ctx.rectangle(-40, -4, 80, 8)
        fill_only(ctx, anko)
        ellipse(ctx, 0, -6, 42, 15)
        fill_ink(ctx, brown, lw=3.0)
        ellipse(ctx, -10, -10, 16, 4)
        fill_only(ctx, hexc("#D88A45"), 0.9)
        if bite:
            ellipse(ctx, 38, -2, 14, 12)
            fill_only(ctx, (1, 1, 1), 0.0)
    else:
        # half: semicircle showing the dark anko cross-section
        # dome up, layered cut face along the bottom edge (pancake / anko / pancake)
        ctx.move_to(-40, 0)
        ctx.arc(0, 0, 40, math.pi, 2 * math.pi)
        ctx.close_path()
        fill_ink(ctx, brown, lw=3.0)
        ctx.rectangle(-40, -2, 80, 16)
        fill_ink(ctx, rim, lw=2.6)
        ctx.rectangle(-38, 3, 76, 6)
        fill_only(ctx, anko)
        ellipse(ctx, -12, -24, 12, 4)
        fill_only(ctx, hexc("#D88A45"), 0.9)
    ctx.restore()


def draw_plate(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    ellipse(ctx, 0, 0, 72, 20)
    fill_ink(ctx, hexc("#FFFFFF"), lw=3.0)
    ellipse(ctx, 0, -1, 48, 12)
    stroke(ctx, lw=2.0, col=hexc("#C9D6DE"))
    ctx.restore()


def draw_chabudai(ctx, s=1.0):
    """Round low tea table, front view (top ellipse + thick rim + stubby legs)."""
    ctx.save()
    ctx.scale(s, s)
    wood, dark, top = hexc("#B9773F"), hexc("#8C5427"), hexc("#CF9256")
    for lx in (-150, 150):
        ctx.rectangle(lx - 16, 10, 32, 92)
        fill_ink(ctx, dark, lw=3.0)
    ctx.move_to(-250, 0)
    ctx.line_to(-250, 26)
    ctx.curve_to(-250, 70, 250, 70, 250, 26)
    ctx.line_to(250, 0)
    ctx.close_path()
    fill_ink(ctx, wood, lw=3.4)
    ellipse(ctx, 0, 0, 250, 46)
    fill_ink(ctx, top, lw=3.4)
    ellipse(ctx, -60, -10, 120, 18)
    fill_only(ctx, hexc("#DCA468"), 0.6)
    ctx.restore()


def draw_time_tv(ctx, s=1.0, glow=1.0, t=0.0, screen_fn=None):
    ctx.save()
    ctx.scale(s, s)
    # antenna
    line(ctx, -10, -78, -48, -132, lw=4)
    line(ctx, 10, -78, 44, -136, lw=4)
    for x, y in ((-48, -132), (44, -136)):
        ellipse(ctx, x, y, 7, 7)
        fill_ink(ctx, hexc("#E8322B"), lw=2.6)
    # body
    ctx.rectangle(-95, -80, 190, 150)
    fill_ink(ctx, hexc("#F1B840"), lw=3.6)
    # screen
    ctx.rectangle(-78, -64, 120, 112)
    fill_ink(ctx, mix(hexc("#25344F"), hexc("#CDEBFF"), glow), lw=3.2)
    if screen_fn is not None:
        ctx.save()
        ctx.rectangle(-78, -64, 120, 112)
        ctx.clip()
        screen_fn(ctx, -78, -64, 120, 112)
        ctx.restore()
    # scanlines
    for yy in range(-60, 48, 7):
        line(ctx, -76, yy, 40, yy, lw=1.2, col=(1, 1, 1), alpha=0.18 * glow)
    # knobs
    for yy in (-40, -2):
        ellipse(ctx, 70, yy, 11, 11)
        fill_ink(ctx, hexc("#7B4A2A"), lw=2.6)
    ctx.rectangle(56, 22, 28, 30)
    fill_ink(ctx, hexc("#D9952A"), lw=2.4)
    # legs
    for lx in (-70, 70):
        ctx.rectangle(lx - 8, 70, 16, 18)
        fill_ink(ctx, hexc("#7B4A2A"), lw=2.6)
    ctx.restore()


PROPS = {
    # props are drawn ~1.35x real size for readability (the reference exaggerates key props)
    "dorayaki": lambda ctx: draw_dorayaki(ctx, 1.35),
    "dorayaki_half": lambda ctx: draw_dorayaki(ctx, 1.3, half=True),
    "dorayaki_half_big": lambda ctx: draw_dorayaki(ctx, 1.6, half=True),
    "dorayaki_half_small": lambda ctx: draw_dorayaki(ctx, 1.05, half=True),
    "time_tv": lambda ctx: draw_time_tv(ctx, 0.9),
}


# ---------------------------------------------------------------------------
# base biped
# ---------------------------------------------------------------------------
class Biped:
    name = "biped"
    hip_y = -90.0
    sit_drop = 50.0
    shoulder = (80.0, -215.0)
    l_upper, l_fore = 60.0, 56.0
    arm_w = 44.0
    arm_col = hexc("#22A3E3")
    neck = (0.0, -262.0)

    def __init__(self):
        self.defaults = dict(BASE_DEFAULTS)
        self.exprs = dict(BASE_EXPRS)
        self.poses: Dict[str, Dict[str, Any]] = {}

    # ---- public ----
    def draw(self, ctx, st: Dict[str, Any]):
        st = dict(st)
        if st.get("flip"):
            st["head_turn"] = -st.get("head_turn", 0.0)
            st["pupil_x"] = -st.get("pupil_x", 0.0)
        ctx.save()
        ctx.translate(st["x"], st["y"])
        ctx.scale(st["s"] * (-1 if st.get("flip") else 1), st["s"])
        alpha = st.get("alpha", 1.0)
        if alpha < 0.999:
            ctx.push_group()
        if st.get("lie", 0) > 0.5:
            self.draw_lying(ctx, st)
        else:
            self.draw_local(ctx, st)
        if alpha < 0.999:
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(alpha)
        ctx.restore()

    # ---- skeleton ----
    def arm_points(self, st, side: int):
        key = "l" if side < 0 else "r"
        sx, sy = self.shoulder
        S = (sx * side, sy)
        tgt = st.get(f"arm_{key}_tgt")
        if tgt is not None:
            T = (tgt[0], tgt[1])
            sh, el = ik_two_bone(S, T, self.l_upper, self.l_fore, side, bend=-1 if T[1] < S[1] - 40 else 1)
        else:
            sh, el = st[f"arm_{key}_sh"], st[f"arm_{key}_el"]
        d1 = limb_dir(sh, side)
        E = (S[0] + d1[0] * self.l_upper, S[1] + d1[1] * self.l_upper)
        d2 = limb_dir(sh + el, side)
        W = (E[0] + d2[0] * self.l_fore, E[1] + d2[1] * self.l_fore)
        return S, E, W, math.atan2(d2[1], d2[0])

    def draw_arm(self, ctx, st, side: int):
        key = "l" if side < 0 else "r"
        S, E, W, ang = self.arm_points(st, side)
        self.draw_arm_tube(ctx, S, E, W)
        prop = st.get(f"prop_{key}")
        ctx.save()
        ctx.translate(*W)
        ctx.rotate(ang - math.pi / 2)
        if prop and prop in PROPS:
            ctx.save()
            ctx.translate(0, self.hand_r_px * 1.7)
            ctx.rotate(-(ang - math.pi / 2) + math.radians(st.get(f"prop_{key}_rot", 0.0)))
            PROPS[prop](ctx)
            ctx.restore()
        self.draw_hand(ctx, st.get(f"hand_{key}", "open"), side, st)
        ctx.restore()

    def draw_arm_tube(self, ctx, S, E, W):
        tube(ctx, [S, E, W], self.arm_w, self.arm_col)

    hand_r_px = 26.0

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, self.hand_r_px * 0.7, self.hand_r_px, self.hand_r_px)
        fill_ink(ctx, (1, 1, 1))

    def draw_mid_prop(self, ctx, st):
        p = st.get("prop_mid")
        if p and p in PROPS:
            _, _, Wl, _ = self.arm_points(st, -1)
            _, _, Wr, _ = self.arm_points(st, 1)
            ctx.save()
            ctx.translate((Wl[0] + Wr[0]) / 2, (Wl[1] + Wr[1]) / 2 + 10)
            ctx.rotate(math.radians(st.get("prop_mid_rot", 0.0)))
            PROPS[p](ctx)
            ctx.restore()

    def draw_local(self, ctx, st):
        drop = st["sit"] * self.sit_drop
        bob = st["bob"]
        if not st.get("legs_hidden"):
            self.draw_legs(ctx, st)
        ctx.save()
        ctx.translate(0, drop + bob)
        hip = (0, self.hip_y)
        ctx.translate(*hip)
        ctx.rotate(math.radians(st["lean"]))
        ctx.scale(1.0, 1.0 + 0.006 * st.get("breath", 0.0))
        ctx.translate(-hip[0], -hip[1])
        for side in (-1, 1):
            if st.get(f"arm_{'l' if side < 0 else 'r'}_back"):
                self.draw_arm(ctx, st, side)
        self.draw_torso(ctx, st)
        ctx.save()
        ctx.translate(*self.neck)
        ctx.rotate(math.radians(st["head_tilt"]))
        ctx.translate(0, st["head_dy"])
        self.draw_head(ctx, st)
        ctx.restore()
        self.draw_over_head(ctx, st)
        self.draw_mid_prop(ctx, st)
        for side in (-1, 1):
            if not st.get(f"arm_{'l' if side < 0 else 'r'}_back"):
                self.draw_arm(ctx, st, side)
        ctx.restore()
        if st.get("zzz", 0) > 0.01:
            self.draw_zzz(ctx, st)

    def draw_over_head(self, ctx, st):
        pass

    def draw_zzz(self, ctx, st, origin=(120, -560)):
        t = st.get("t", 0)
        for i in range(3):
            ph = (t * 0.6 + i / 3.0) % 1.0
            x = origin[0] + ph * 70 + i * 6
            y = origin[1] - ph * 120
            sz = 18 + ph * 16
            a = math.sin(ph * math.pi) * st["zzz"]
            ctx.save()
            ctx.translate(x, y)
            ctx.move_to(-sz / 2, -sz / 2)
            ctx.line_to(sz / 2, -sz / 2)
            ctx.line_to(-sz / 2, sz / 2)
            ctx.line_to(sz / 2, sz / 2)
            stroke(ctx, lw=4.0, col=hexc("#3A4C7A"), alpha=a)
            ctx.restore()

    # to implement
    def draw_legs(self, ctx, st): ...
    def draw_torso(self, ctx, st): ...
    def draw_head(self, ctx, st): ...
    def draw_lying(self, ctx, st): ...


# ---------------------------------------------------------------------------
# DORAEMON
# ---------------------------------------------------------------------------
class Doraemon(Biped):
    name = "doraemon"
    BLUE = hexc("#26A6E6")
    BLUE_D = hexc("#1B8BC6")
    WHITE = (1.0, 1.0, 1.0)
    RED = hexc("#E6312B")
    BELL = hexc("#F7C81E")
    hip_y = -90.0
    sit_drop = 48.0
    shoulder = (84.0, -214.0)
    l_upper, l_fore = 58.0, 56.0
    arm_w = 46.0
    arm_col = BLUE
    neck = (0.0, -262.0)
    hand_r_px = 27.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=14.0, arm_l_el=-8.0, arm_r_sh=14.0, arm_r_el=-8.0,
                                  hand_l="ball", hand_r="ball"))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=14, arm_l_el=-8, arm_r_sh=14, arm_r_el=-8,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          arm_l_back=False, arm_r_back=False, head_tilt=0, head_dy=0, legs_hidden=False)
        P["sit"] = dict(P["stand"], sit=1.0)
        P["sit_table"] = dict(P["stand"], sit=1.0, legs_hidden=True)
        # rock-paper-scissors: fist raised beside head / fist punched down-forward
        # (Doraemon usually sits screen-right, so his throwing arm is the screen-left arm)
        P["rps_ready"] = dict(arm_l_tgt=(-150, -335), arm_r_tgt=(80, -150), prop_l=None, prop_r=None, prop_mid=None)
        P["rps_pump"] = dict(arm_l_tgt=(-155, -270), arm_r_tgt=(80, -150))
        P["rps_throw"] = dict(arm_l_tgt=(-178, -215), arm_r_tgt=(80, -150), lean=-3)
        P["look_hand"] = dict(arm_r_tgt=(70, -300), arm_l_tgt=(-75, -150), head_tilt=6)
        P["cheer"] = dict(arm_l_tgt=(-150, -350), arm_r_tgt=(150, -350), lean=0)
        P["eat"] = dict(arm_r_tgt=(36, -300), arm_l_tgt=(-40, -235), prop_r="dorayaki", prop_r_rot=-8)
        P["hold_dora_r"] = dict(arm_r_tgt=(120, -285), prop_r="dorayaki", prop_r_rot=0)
        P["hands_chest"] = dict(arm_l_tgt=(-34, -262), arm_r_tgt=(34, -262))
        P["break_hold"] = dict(arm_l_tgt=(-52, -292), arm_r_tgt=(52, -292), prop_mid="dorayaki")
        P["break_apart"] = dict(arm_l_tgt=(-112, -300), arm_r_tgt=(112, -300), prop_mid=None,
                                prop_l="dorayaki_half_small", prop_r="dorayaki_half_big", prop_l_rot=0, prop_r_rot=0)
        P["give_l"] = dict(arm_l_tgt=(-192, -266), prop_l="dorayaki_half_big", arm_r_tgt=(70, -270),
                           prop_r="dorayaki_half_small", prop_mid=None, lean=-5)
        P["hold_small"] = dict(arm_l_tgt=(-60, -190), prop_l=None, arm_r_tgt=(70, -275),
                               prop_r="dorayaki_half_small", prop_mid=None, lean=0)
        P["eat_small"] = dict(arm_r_tgt=(36, -305), arm_l_tgt=(-60, -190), prop_r="dorayaki_half_small",
                              prop_l=None, prop_mid=None, lean=0)
        P["receive_half"] = dict(arm_l_tgt=(-150, -230), prop_l="dorayaki_half", arm_r_tgt=(70, -170), prop_r=None)
        P["hold_half"] = dict(arm_l_tgt=(-40, -220), prop_l="dorayaki_half", arm_r_tgt=(60, -180), prop_r=None)
        P["wipe_tears"] = dict(arm_l_tgt=(-40, -290), arm_r_tgt=(40, -290))
        P["hold_tv"] = dict(arm_l_tgt=(-70, -205), arm_r_tgt=(70, -205), prop_mid="time_tv")
        P["reach_pocket"] = dict(arm_r_tgt=(20, -170), arm_l_tgt=(-70, -150))
        P["arms_down"] = dict(arm_l_tgt=None, arm_r_tgt=None, arm_l_sh=14, arm_l_el=-8, arm_r_sh=14, arm_r_el=-8)

    # legs ------------------------------------------------------------------
    def draw_legs(self, ctx, st):
        drop = st["sit"] * self.sit_drop
        bob = st["bob"]
        if st["sit"] > 0.5:
            # seated on the floor: stubby legs toward camera, feet ovals in front
            for side in (-1, 1):
                ellipse(ctx, side * 52, -14, 50, 24, rot=side * 0.12)
                fill_ink(ctx, self.WHITE)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 38, -88 + drop + bob)
            a = st[f"leg_{key}_hip"]
            d = limb_dir(a, side)
            foot = (hip[0] + d[0] * 62, hip[1] + d[1] * 62)
            tube(ctx, [hip, foot], 58, self.BLUE)
            ellipse(ctx, foot[0] + side * 8, foot[1] + 2, 52, 21)
            fill_ink(ctx, self.WHITE)

    # torso -----------------------------------------------------------------
    def draw_torso(self, ctx, st):
        # tail (behind body, right side)
        line(ctx, 88, -108, 108, -102, lw=3)
        ellipse(ctx, 114, -100, 13, 13)
        fill_ink(ctx, self.RED, lw=3)
        # body
        ctx.move_to(-82, -248)
        ctx.curve_to(-96, -200, -104, -120, -96, -60)
        ctx.curve_to(-90, -40, -30, -40, 0, -46)
        ctx.curve_to(30, -40, 90, -40, 96, -60)
        ctx.curve_to(104, -120, 96, -200, 82, -248)
        ctx.close_path()
        fill_ink(ctx, self.BLUE)
        # belly + pocket
        ellipse(ctx, 0, -152, 76, 80)
        fill_ink(ctx, self.WHITE)
        ctx.move_to(-56, -150)
        ctx.curve_to(-56, -96, 56, -96, 56, -150)
        ctx.close_path()
        fill_ink(ctx, self.WHITE, lw=3.0)

    def draw_over_head(self, ctx, st):
        # red collar + bell sit in front of the head bottom
        ctx.move_to(-92, -246)
        ctx.curve_to(-40, -226, 40, -226, 92, -246)
        ctx.line_to(92, -228)
        ctx.curve_to(40, -208, -40, -208, -92, -228)
        ctx.close_path()
        fill_ink(ctx, self.RED)
        ellipse(ctx, 0, -205, 22, 22)
        fill_ink(ctx, self.BELL)
        line(ctx, -20, -210, 20, -210, lw=2.6)
        ellipse(ctx, 0, -196, 5, 5)
        fill_only(ctx, INK)
        line(ctx, 0, -196, 0, -186, lw=2.4)

    # head ------------------------------------------------------------------
    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 34.0
        hc = (0.0, -140.0)
        ellipse(ctx, hc[0], hc[1], 166, 160)
        fill_ink(ctx, self.BLUE)
        # white face
        ellipse(ctx, hc[0] + turn * 16, -122, 140, 122)
        fill_ink(ctx, self.WHITE)
        self._eyes(ctx, st, fx)
        # nose + philtrum
        nx, ny = fx * 1.05, -168
        ctx.move_to(nx, ny + 18)
        ctx.line_to(fx * 0.9, -58 if st["mouth"] not in ("cry", "grin") else -96)
        stroke(ctx, lw=3.0)
        self._mouth(ctx, st, fx * 0.9)
        ellipse(ctx, nx, ny, 19, 19)
        fill_ink(ctx, self.RED)
        ellipse(ctx, nx - 6, ny - 6, 6, 5)
        fill_only(ctx, (1, 1, 1), 0.95)
        # whiskers
        for side in (-1, 1):
            k = 1.0 - 0.35 * max(0.0, turn * side)
            for i, (y0, y1) in enumerate(((-150, -176), (-128, -130), (-106, -84))):
                x0 = fx + side * 46
                x1 = fx + side * 46 + side * 104 * k
                line(ctx, x0, y0, x1, y1, lw=2.6)
        blush(ctx, fx - 92, -120, 22, 11, st["blush"])
        blush(ctx, fx + 92, -120, 22, 11, st["blush"])
        # tears
        if st["tears"] > 0.01:
            for side in (-1, 1):
                ex = fx + side * 34
                tear_stream(ctx, ex + side * 6, -186, -186 + 210 * st["tears"], 20, st.get("t", 0), alpha=min(1, st["tears"] * 1.5))
        sweat_drop(ctx, 150, -250, 14, st["sweat"])

    def _eyes(self, ctx, st, fx):
        eo = st["eye_open"]
        shape = st["eyes"]
        for side in (-1, 1):
            cx, cy, rx, ry = fx + side * 37, -226, 37, 50
            if shape == "happy":
                ctx.move_to(cx - 24, cy + 14)
                ctx.curve_to(cx - 12, cy - 18, cx + 12, cy - 18, cx + 24, cy + 14)
                stroke(ctx, lw=5.0)
                continue
            if shape == "sad_closed":
                ctx.move_to(cx - 24, cy - 2)
                ctx.curve_to(cx - 10, cy + 14, cx + 10, cy + 14, cx + 24, cy - 2)
                stroke(ctx, lw=5.0)
                continue
            if shape == "sleep":
                ctx.move_to(cx - 22, cy + 6)
                ctx.curve_to(cx - 8, cy + 16, cx + 8, cy + 16, cx + 22, cy + 6)
                stroke(ctx, lw=4.0)
                continue
            # eye white (blink squashes from the top, bottom anchored)
            ery = ry * max(0.0, eo)
            if eo < 0.12:
                ctx.move_to(cx - 26, cy + ry * 0.55)
                ctx.curve_to(cx - 10, cy + ry * 0.75, cx + 10, cy + ry * 0.75, cx + 26, cy + ry * 0.55)
                stroke(ctx, lw=4.0)
                continue
            ecy = cy + (ry - ery)
            ellipse(ctx, cx, ecy, rx, ery)
            fill_ink(ctx, self.WHITE)
            # pupil
            ps = st["pupil_s"] * (1.0 + 0.25 * st["shine"])
            px = cx + st["pupil_x"] * rx * 0.42 - side * 6
            py = ecy + 6 + st["pupil_y"] * ery * 0.45
            ctx.save()
            ellipse(ctx, cx, ecy, rx - 2, ery - 2)
            ctx.clip()
            ellipse(ctx, px, py, 9.5 * ps, 12.5 * ps)
            fill_only(ctx, INK)
            if st["shine"] > 0.05:
                ellipse(ctx, px - 3 * ps, py - 4 * ps, 3.6 * ps, 4.2 * ps)
                fill_only(ctx, (1, 1, 1), min(1, st["shine"] * 1.2))
            # eyelid droop (sad: inner corner up / angry: inner corner down)
            lid = st["lid"]
            if lid > 0.02:
                br = st["brow"]
                inner_y = ecy - ery + ery * 2 * lid * (1.0 - 0.6 * br)
                outer_y = ecy - ery + ery * 2 * lid * (1.0 + 0.6 * br)
                ix, ox = cx - side * rx, cx + side * rx
                ctx.move_to(ix, ecy - ery - 4)
                ctx.line_to(ix, inner_y)
                ctx.line_to(ox, outer_y)
                ctx.line_to(ox, ecy - ery - 4)
                ctx.close_path()
                fill_only(ctx, self.WHITE)
                line(ctx, ix, inner_y, ox, outer_y, lw=3.4)
            ctx.restore()
            ellipse(ctx, cx, ecy, rx, ery)
            stroke(ctx, lw=LW)
            # brow-less character: slanted worry lines above the eyes for strong sadness
            if st["brow"] > 0.6 and st["lid"] < 0.05:
                line(ctx, cx - side * 10, ecy - ery - 14, cx + side * 26, ecy - ery - 4, lw=3.2)

    def _mouth(self, ctx, st, mx):
        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "smile_closed", "frown", "wavy"):
            m = "talk"
        red, tongue = hexc("#E2382D"), hexc("#F2766A")
        if m == "smile":
            ctx.move_to(mx - 96, -100)
            ctx.curve_to(mx - 40, -86, mx + 40, -86, mx + 96, -100)
            ctx.curve_to(mx + 80, -30, mx - 80, -30, mx - 96, -100)
            ctx.close_path()
            fill_ink(ctx, red)
            ctx.save()
            ctx.move_to(mx - 96, -100)
            ctx.curve_to(mx - 40, -86, mx + 40, -86, mx + 96, -100)
            ctx.curve_to(mx + 80, -30, mx - 80, -30, mx - 96, -100)
            ctx.clip()
            ellipse(ctx, mx, -44, 54, 26)
            fill_only(ctx, tongue)
            ctx.restore()
        elif m == "grin":
            ctx.move_to(mx - 100, -108)
            ctx.curve_to(mx - 40, -96, mx + 40, -96, mx + 100, -108)
            ctx.curve_to(mx + 86, -14, mx - 86, -14, mx - 100, -108)
            ctx.close_path()
            fill_ink(ctx, red)
            ctx.save()
            ctx.move_to(mx - 100, -108)
            ctx.curve_to(mx - 40, -96, mx + 40, -96, mx + 100, -108)
            ctx.curve_to(mx + 86, -14, mx - 86, -14, mx - 100, -108)
            ctx.clip()
            ellipse(ctx, mx, -30, 60, 30)
            fill_only(ctx, tongue)
            ctx.restore()
        elif m == "chomp":
            ellipse(ctx, mx, -72, 46, 30)
            fill_ink(ctx, red)
            ellipse(ctx, mx, -58, 26, 12)
            fill_only(ctx, tongue)
        elif m == "smile_closed":
            ctx.move_to(mx - 70, -70)
            ctx.curve_to(mx - 30, -46, mx + 30, -46, mx + 70, -70)
            stroke(ctx, lw=3.6)
        elif m == "frown":
            ctx.move_to(mx - 46, -46)
            ctx.curve_to(mx - 20, -66, mx + 20, -66, mx + 46, -46)
            stroke(ctx, lw=3.6)
        elif m == "wavy":
            pts = [(mx - 50 + i * 12.5, -58 + (5 if i % 2 else -5)) for i in range(9)]
            smooth_path(ctx, pts)
            stroke(ctx, lw=3.4)
        elif m == "o":
            ellipse(ctx, mx, -62, 20, 24)
            fill_ink(ctx, red)
        elif m == "cry":
            ctx.move_to(mx - 70, -96)
            ctx.line_to(mx + 70, -96)
            ctx.curve_to(mx + 60, -20, mx - 60, -20, mx - 70, -96)
            ctx.close_path()
            fill_ink(ctx, red)
            ellipse(ctx, mx, -36, 36, 14)
            fill_only(ctx, tongue)
        elif m == "talk":
            op = 8 + 26 * talk
            ellipse(ctx, mx, -62, 34, op)
            fill_ink(ctx, red)
        else:  # neutral
            line(ctx, mx - 44, -58, mx + 44, -58, lw=3.4)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# NOBITA
# ---------------------------------------------------------------------------
class Nobita(Biped):
    name = "nobita"
    SKIN = hexc("#FBE0C4")
    SKIN_D = hexc("#E9BE9A")
    HAIR = hexc("#2F2C35")
    SHIRT = hexc("#F7D51D")
    SHORTS = hexc("#2E3E86")
    SOCK = (1.0, 1.0, 1.0)
    SHOE = hexc("#8EC7EE")
    hip_y = -250.0
    sit_drop = 168.0
    shoulder = (58.0, -452.0)
    l_upper, l_fore = 84.0, 80.0
    arm_w = 32.0
    arm_col = SHIRT
    neck = (0.0, -472.0)
    hand_r_px = 17.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=10.0, arm_l_el=-8.0, arm_r_sh=10.0, arm_r_el=-8.0,
                                  hand_l="open", hand_r="open"))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-8, arm_r_sh=10, arm_r_el=-8,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
                          head_tilt=0, head_dy=0, legs_hidden=False, lie=0.0)
        P["sit"] = dict(P["stand"], sit=1.0)
        P["sit_table"] = dict(P["stand"], sit=1.0, legs_hidden=True)
        # (Nobita usually sits screen-left, so his throwing arm is the screen-right arm)
        P["rps_ready"] = dict(arm_r_tgt=(140, -600), hand_r="fist", arm_l_tgt=(-60, -330), hand_l="open",
                              prop_l=None, prop_r=None, prop_mid=None)
        P["rps_pump"] = dict(arm_r_tgt=(150, -520), hand_r="fist", arm_l_tgt=(-60, -330), hand_l="open")
        P["rps_scissors"] = dict(arm_r_tgt=(205, -470), hand_r="scissors", arm_l_tgt=(-60, -330), hand_l="open", lean=4)
        P["slump"] = dict(arm_l_tgt=None, arm_r_tgt=None, arm_l_sh=4, arm_l_el=-4, arm_r_sh=4, arm_r_el=-4,
                          hand_l="open", hand_r="open", lean=0, head_tilt=-8, head_dy=10)
        P["scratch_head"] = dict(arm_r_tgt=(60, -640), hand_r="open", arm_l_tgt=None, arm_l_sh=8, arm_l_el=-6,
                                 head_tilt=-7)
        P["hands_lap"] = dict(arm_l_tgt=(-30, -310), arm_r_tgt=(30, -310), hand_l="open", hand_r="open")
        P["break_hold"] = dict(arm_l_tgt=(-52, -400), arm_r_tgt=(52, -400), hand_l="fist", hand_r="fist", prop_mid="dorayaki")
        P["break_apart"] = dict(arm_l_tgt=(-90, -410), arm_r_tgt=(90, -410), hand_l="fist", hand_r="fist", prop_mid=None,
                                prop_l="dorayaki_half", prop_r="dorayaki_half")
        P["offer_r"] = dict(arm_r_tgt=(185, -400), hand_r="fist", prop_r="dorayaki_half", arm_l_tgt=(-40, -360),
                            hand_l="fist", prop_l="dorayaki_half", prop_mid=None, lean=5)
        P["hold_own_half"] = dict(arm_r_tgt=(60, -330), hand_r="open", prop_r=None, arm_l_tgt=(-40, -380),
                                  hand_l="fist", prop_l="dorayaki_half", prop_mid=None, lean=0)
        P["receive"] = dict(arm_l_tgt=(-150, -390), hand_l="fist", prop_l=None, arm_r_tgt=None, arm_r_sh=10, arm_r_el=-8,
                            hand_r="open", prop_r=None)
        P["receive_big"] = dict(arm_r_tgt=(150, -420), hand_r="fist", prop_r="dorayaki_half_big", arm_l_tgt=(-50, -340),
                                hand_l="open", prop_l=None, prop_mid=None, lean=2)
        P["hold_big"] = dict(arm_r_tgt=(50, -400), hand_r="fist", prop_r="dorayaki_half_big", arm_l_tgt=(-50, -340),
                             hand_l="open", prop_l=None, prop_mid=None, lean=0)
        P["hold_half_eat"] = dict(arm_r_tgt=(48, -470), hand_r="fist", prop_r="dorayaki_half_big",
                                  arm_l_tgt=(-50, -340), hand_l="open", prop_l=None, prop_mid=None)
        P["hand_heart"] = dict(arm_l_tgt=(-10, -400), arm_r_tgt=(10, -390), hand_l="open", hand_r="open")
        P["lie"] = dict(lie=1.0)

    # legs ------------------------------------------------------------------
    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            # cross-legged on the floor (front view)
            hy = -82 + bob
            for side in (-1, 1):
                knee = (side * 92, -40 + bob)
                ankle = (-side * 18, -20 + bob)
                tube(ctx, [(side * 30, hy), knee], 32, self.SKIN)
                tube(ctx, [knee, ankle], 28, self.SKIN)
                ctx.save()
                tube(ctx, [(ankle[0] + side * 30, ankle[1]), ankle], 24, self.SOCK)
                ctx.restore()
            for side in (-1, 1):
                ellipse(ctx, -side * 30, -14 + bob, 32, 14)
                fill_ink(ctx, self.SHOE)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 30, -244 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 108, hip[1] + d1[1] * 108)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 112, knee[1] + d2[1] * 112)
            tube(ctx, [hip, knee, ankle], 24, self.SKIN)
            sock_top = (knee[0] + d2[0] * 50, knee[1] + d2[1] * 50)
            tube(ctx, [sock_top, ankle], 27, self.SOCK)
            ellipse(ctx, ankle[0] + side * 10, ankle[1] + 4, 42, 17)
            fill_ink(ctx, self.SHOE)
            line(ctx, ankle[0] - 12 + side * 10, ankle[1] - 4, ankle[0] + 22 + side * 10, ankle[1] - 4, lw=2.4,
                 col=hexc("#5C93BE"))

    # torso -----------------------------------------------------------------
    def draw_torso(self, ctx, st):
        # shorts
        ctx.move_to(-64, -304)
        ctx.line_to(64, -304)
        ctx.line_to(70, -232)
        ctx.line_to(6, -232)
        ctx.line_to(0, -250)
        ctx.line_to(-6, -232)
        ctx.line_to(-70, -232)
        ctx.close_path()
        fill_ink(ctx, self.SHORTS)
        # neck
        ctx.rectangle(-16, -486, 32, 30)
        fill_ink(ctx, self.SKIN)
        # shirt
        ctx.move_to(-48, -466)
        ctx.curve_to(-66, -462, -72, -448, -70, -420)
        ctx.line_to(-66, -298)
        ctx.curve_to(-30, -292, 30, -292, 66, -298)
        ctx.line_to(70, -420)
        ctx.curve_to(72, -448, 66, -462, 48, -466)
        ctx.close_path()
        fill_ink(ctx, self.SHIRT)
        # collar
        for side in (-1, 1):
            ctx.move_to(0, -440)
            ctx.line_to(side * 40, -470)
            ctx.line_to(side * 46, -444)
            ctx.close_path()
            fill_ink(ctx, (1, 1, 1), lw=3.0)

    # head ------------------------------------------------------------------
    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 22.0
        hcy = -92.0
        # ears (far ear hides on strong turn)
        for side in (-1, 1):
            if turn * side < -0.5:
                continue
            ellipse(ctx, side * 90 + turn * 8, -88, 17, 21)
            fill_ink(ctx, self.SKIN)
        # face
        ellipse(ctx, turn * 6, hcy, 92, 98)
        fill_ink(ctx, self.SKIN)
        # hair cap
        ctx.move_to(-96 + turn * 4, -70)
        ctx.curve_to(-104, -150, -60, -198, 0 + turn * 6, -198)
        ctx.curve_to(60, -198, 104, -150, 96 + turn * 4, -70)
        ctx.line_to(84 + turn * 4, -98)
        ctx.curve_to(70, -128, 40, -146, 10 + fx, -142)
        ctx.line_to(-6 + fx, -132)
        ctx.line_to(-18 + fx, -144)
        ctx.curve_to(-50, -140, -76, -124, -86 + turn * 4, -96)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)
        # cowlick
        ctx.move_to(70, -180)
        ctx.curve_to(86, -196, 98, -206, 112, -204)
        ctx.move_to(74, -176)
        ctx.curve_to(92, -184, 104, -184, 116, -176)
        stroke(ctx, lw=3.2)
        # brows
        br = st["brow"]
        for side in (-1, 1):
            bx = fx + side * 38
            inner = (bx - side * 16, -136 - 9 * br)
            outer = (bx + side * 16, -136 + 7 * br)
            line(ctx, inner[0], inner[1], outer[0], outer[1], lw=4.2)
        # glasses
        lens_r = 33
        for side in (-1, 1):
            gx = fx + side * 38
            ellipse(ctx, gx, -98, lens_r, lens_r)
            fill_ink(ctx, (1, 1, 1), lw=3.4)
        line(ctx, fx - 5, -102, fx + 5, -102, lw=3.4)
        for side in (-1, 1):
            if turn * side < -0.5:
                continue
            line(ctx, fx + side * 71, -100, side * 88 + turn * 8, -96, lw=3.0)
        # eyes inside lenses
        self._eyes(ctx, st, fx, lens_r)
        # nose
        nx = fx * 1.25
        ctx.move_to(nx - 4, -78)
        ctx.curve_to(nx + 10, -70, nx + 10, -60, nx - 2, -58)
        stroke(ctx, lw=3.0)
        self._mouth(ctx, st, fx * 1.2)
        blush(ctx, fx - 56, -56, 16, 8, st["blush"])
        blush(ctx, fx + 56, -56, 16, 8, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 40, -68, -68 + 150 * st["tears"], 15, st.get("t", 0),
                            alpha=min(1, st["tears"] * 1.5))
        sweat_drop(ctx, 100, -150, 12, st["sweat"])

    def _eyes(self, ctx, st, fx, lens_r):
        shape = st["eyes"]
        eo = st["eye_open"]
        for side in (-1, 1):
            cx, cy = fx + side * 38, -98
            if shape in ("happy",):
                ctx.move_to(cx - 14, cy + 6)
                ctx.curve_to(cx - 6, cy - 10, cx + 6, cy - 10, cx + 14, cy + 6)
                stroke(ctx, lw=4.0)
                continue
            if shape in ("sad_closed", "sleep"):
                ctx.move_to(cx - 14, cy - 2)
                ctx.curve_to(cx - 6, cy + 8, cx + 6, cy + 8, cx + 14, cy - 2)
                stroke(ctx, lw=4.0)
                continue
            if eo < 0.3:
                line(ctx, cx - 12, cy + 2, cx + 12, cy + 2, lw=3.6)
                continue
            ps = st["pupil_s"] * (1 + 0.3 * st["shine"])
            px = cx + st["pupil_x"] * 13 - side * 3
            py = cy + 2 + st["pupil_y"] * 11
            ellipse(ctx, px, py, 6.5 * ps, 8.0 * ps * max(0.4, eo))
            fill_only(ctx, INK)
            if st["shine"] > 0.05:
                ellipse(ctx, px - 2 * ps, py - 3 * ps, 2.2 * ps, 2.6 * ps)
                fill_only(ctx, (1, 1, 1), min(1, st["shine"]))
            if st["lid"] > 0.05:
                br = st["brow"]
                y_in = cy - 10 + 4 * st["lid"] - 6 * br * st["lid"]
                y_out = cy - 10 + 4 * st["lid"] + 6 * br * st["lid"]
                line(ctx, cx - side * 14, y_in, cx + side * 14, y_out, lw=3.0)

    def _mouth(self, ctx, st, mx):
        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "smile_closed", "frown", "wavy"):
            m = "talk"
        red, tongue = hexc("#D9473E"), hexc("#F08A7E")
        y = -38
        if m == "smile":
            ctx.move_to(mx - 30, y - 6)
            ctx.curve_to(mx - 14, y - 2, mx + 14, y - 2, mx + 30, y - 6)
            ctx.curve_to(mx + 22, y + 22, mx - 22, y + 22, mx - 30, y - 6)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.0)
            ellipse(ctx, mx, y + 10, 12, 5)
            fill_only(ctx, tongue)
        elif m == "grin":
            ctx.move_to(mx - 36, y - 10)
            ctx.curve_to(mx - 14, y - 4, mx + 14, y - 4, mx + 36, y - 10)
            ctx.curve_to(mx + 28, y + 30, mx - 28, y + 30, mx - 36, y - 10)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.0)
            ellipse(ctx, mx, y + 14, 15, 7)
            fill_only(ctx, tongue)
        elif m == "chomp":
            ellipse(ctx, mx, y + 2, 18, 14)
            fill_ink(ctx, red, lw=3.0)
        elif m == "smile_closed":
            ctx.move_to(mx - 22, y - 4)
            ctx.curve_to(mx - 8, y + 8, mx + 8, y + 8, mx + 22, y - 4)
            stroke(ctx, lw=3.2)
        elif m == "frown":
            ctx.move_to(mx - 18, y + 6)
            ctx.curve_to(mx - 8, y - 4, mx + 8, y - 4, mx + 18, y + 6)
            stroke(ctx, lw=3.2)
        elif m == "wavy":
            pts = [(mx - 20 + i * 5, y + (3 if i % 2 else -3)) for i in range(9)]
            smooth_path(ctx, pts)
            stroke(ctx, lw=3.0)
        elif m == "o":
            ellipse(ctx, mx, y + 2, 10, 13)
            fill_ink(ctx, red, lw=3.0)
        elif m == "cry":
            ctx.move_to(mx - 28, y - 8)
            ctx.line_to(mx + 28, y - 8)
            ctx.curve_to(mx + 22, y + 26, mx - 22, y + 26, mx - 28, y - 8)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.0)
        elif m == "talk":
            ellipse(ctx, mx, y + 2, 14, 3 + 11 * talk)
            fill_ink(ctx, red, lw=3.0)
        else:
            line(ctx, mx - 14, y, mx + 14, y, lw=3.2)

    def draw_hand(self, ctx, shape, side, st):
        skin = self.SKIN
        r = self.hand_r_px
        if shape == "scissors":
            for k in (-1, 1):
                ctx.save()
                ctx.translate(k * 4, 18)
                ctx.rotate(-k * 0.28)
                ctx.move_to(0, 0)
                ctx.line_to(0, 30)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                stroke(ctx, lw=13 + 2 * LW, col=INK)
                ctx.move_to(0, 0)
                ctx.line_to(0, 30)
                stroke(ctx, lw=13, col=skin)
                ctx.restore()
            ellipse(ctx, 0, 12, r, r * 0.95)
            fill_ink(ctx, skin)
            line(ctx, -side * 6, 6, -side * 12, 16, lw=2.4)
            return
        if shape == "fist":
            ellipse(ctx, 0, 12, r, r * 0.95)
            fill_ink(ctx, skin)
            line(ctx, -8, 16, 8, 16, lw=2.2)
            return
        # open mitten hand with thumb
        ellipse(ctx, side * 12, 8, 7, 11, rot=-side * 0.6)
        fill_ink(ctx, skin, lw=3.0)
        ellipse(ctx, 0, 16, r * 0.9, r * 1.15)
        fill_ink(ctx, skin)
        for k in (-1, 0, 1):
            line(ctx, k * 6, 26, k * 6, 33, lw=2.0)

    def draw_lying(self, ctx, st):
        """Sleeping on a futon: pillow + blanket + head on its side (local origin = futon center floor)."""
        ctx.save()
        mat = hexc("#F4F1E8")
        ctx.rectangle(-300, -40, 600, 60)
        fill_ink(ctx, mat)
        ellipse(ctx, -210, -60, 80, 34)
        fill_ink(ctx, (1, 1, 1))
        # head on pillow (rotated)
        ctx.save()
        ctx.translate(-200, -40)
        ctx.rotate(math.radians(-78))
        ctx.scale(0.95, 0.95)
        hs = dict(st, head_turn=0.0)
        self.draw_head(ctx, hs)
        ctx.restore()
        # blanket
        b = st.get("breath", 0.0)
        ctx.move_to(-130, -30)
        ctx.curve_to(-120, -120 - 4 * b, 240, -118 - 4 * b, 290, -40)
        ctx.line_to(290, 0)
        ctx.line_to(-140, 0)
        ctx.close_path()
        fill_ink(ctx, hexc("#7FB8E8"))
        for k in range(4):
            ctx.move_to(-80 + k * 90, -78)
            ctx.line_to(-60 + k * 90, -10)
            stroke(ctx, lw=2.2, col=hexc("#5C94C8"))
        ctx.restore()
        if st.get("zzz", 0) > 0.01:
            self.draw_zzz(ctx, st, origin=(-150, -220))


CAST = {"doraemon": Doraemon, "nobita": Nobita}

# Register modular franchise casts without touching Doraemon/Nobita (preserves 006 regression)
from cast import (EXTRA_CAST, EXTRA_PROPS, DoomSon, DoomWife, DrDoom, Jerry, LatveriaChild, MrBean,
                  OwnerLegs, Teddy, Tom, TonyVictor, YoungVictor)
from cast.dr_doom import draw_anvil_forge, draw_iron_helmet, draw_lab_machine, draw_wood_mask
from cast.mr_bean import draw_cake, draw_card
from cast.tom_jerry import draw_cheese, draw_mousetrap, draw_suitcase

CAST.update(EXTRA_CAST)
PROPS.update(EXTRA_PROPS)
