#!/usr/bin/env python3
"""
engine/cast/tom_jerry.py — Procedural on-model Tom, Jerry, OwnerLegs (classic waist-down), and props.
"""
from __future__ import annotations

import math
from typing import Any, Dict

from toon_cast import Biped
from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, limb_dir,
                      line, mix, smooth_path, stroke, sweat_drop, tear_stream, tube)


# ---------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------
def draw_cheese(ctx, s: float = 1.35):
    ctx.save()
    ctx.scale(s, s)
    top, front, side = hexc("#FCD94C"), hexc("#F4BE2C"), hexc("#E2A41E")
    # wedge top
    ctx.move_to(-38, -6)
    ctx.line_to(36, -24)
    ctx.line_to(42, 4)
    ctx.line_to(-34, 10)
    ctx.close_path()
    fill_ink(ctx, top, lw=2.8)
    # front face
    ctx.move_to(-34, 10)
    ctx.line_to(42, 4)
    ctx.line_to(42, 26)
    ctx.line_to(-34, 28)
    ctx.close_path()
    fill_ink(ctx, front, lw=2.8)
    # Swiss holes
    for hx, hy, rx, ry in ((-10, 17, 7, 5), (16, 15, 8, 6), (30, 19, 4.5, 4), (4, -6, 7, 3.5), (22, -11, 5, 2.5)):
        ellipse(ctx, hx, hy, rx, ry)
        fill_ink(ctx, side, lw=1.8)
    ctx.restore()


def draw_mousetrap(ctx, s: float = 1.25):
    ctx.save()
    ctx.scale(s, s)
    wood, wood_d, metal = hexc("#D49B5A"), hexc("#A87038"), hexc("#7E8791")
    ctx.move_to(-66, 8)
    ctx.line_to(66, 8)
    ctx.line_to(56, -14)
    ctx.line_to(-56, -14)
    ctx.close_path()
    fill_ink(ctx, wood, lw=3.0)
    ctx.rectangle(-66, 8, 132, 12)
    fill_ink(ctx, wood_d, lw=2.8)
    # wire bail & spring
    ctx.move_to(-42, -4)
    ctx.line_to(-42, -26)
    ctx.line_to(26, -26)
    ctx.line_to(26, -4)
    stroke(ctx, lw=4.2, col=metal)
    ellipse(ctx, -6, -4, 9, 9)
    fill_ink(ctx, hexc("#C98C3E"), lw=2.4)
    # tiny cheese bait
    ctx.save()
    ctx.translate(34, -10)
    draw_cheese(ctx, 0.36)
    ctx.restore()
    ctx.restore()


def draw_broom(ctx, s: float = 1.0):
    ctx.save()
    ctx.scale(s, s)
    # handle (vertical, gripped around y=0)
    ctx.rectangle(-7, -190, 14, 260)
    fill_ink(ctx, hexc("#B67B42"), lw=3.0)
    # binding
    ctx.rectangle(-16, 62, 32, 18)
    fill_ink(ctx, hexc("#D63E34"), lw=2.8)
    # straw fan
    ctx.move_to(-16, 80)
    ctx.line_to(16, 80)
    ctx.line_to(48, 165)
    ctx.line_to(-48, 165)
    ctx.close_path()
    fill_ink(ctx, hexc("#E8C468"), lw=3.2)
    for k in (-28, -14, 0, 14, 28):
        line(ctx, k * 0.45, 84, k, 162, lw=2.0, col=hexc("#A98232"))
    ctx.restore()


def draw_milk_bowl(ctx, s: float = 1.2):
    ctx.save()
    ctx.scale(s, s)
    ctx.move_to(-52, 0)
    ctx.line_to(-60, 26)
    ctx.curve_to(-30, 38, 30, 38, 60, 26)
    ctx.line_to(52, 0)
    ctx.close_path()
    fill_ink(ctx, hexc("#D94A4A"), lw=3.0)
    ellipse(ctx, 0, 0, 52, 14)
    fill_ink(ctx, hexc("#FDFBF4"), lw=3.0)
    ctx.restore()


def draw_suitcase(ctx, s: float = 1.15):
    ctx.save()
    ctx.scale(s, s)
    # handle
    ctx.move_to(-26, -68)
    ctx.curve_to(-26, -94, 26, -94, 26, -68)
    stroke(ctx, lw=8, col=hexc("#5A3620"))
    # body
    ctx.rectangle(-76, -68, 152, 108)
    fill_ink(ctx, hexc("#9E643B"), lw=3.4)
    for sx in (-46, 46):
        ctx.rectangle(sx - 7, -68, 14, 108)
        fill_ink(ctx, hexc("#6D4124"), lw=2.4)
        ctx.rectangle(sx - 9, -22, 18, 12)
        fill_ink(ctx, hexc("#E5BC48"), lw=2.0)
    ctx.restore()


TJ_PROPS = {
    "cheese": lambda ctx: draw_cheese(ctx, 1.3),
    "cheese_small": lambda ctx: draw_cheese(ctx, 0.88),
    "mousetrap": lambda ctx: draw_mousetrap(ctx, 1.15),
    "broom": lambda ctx: draw_broom(ctx, 1.05),
    "milk_bowl": lambda ctx: draw_milk_bowl(ctx, 1.1),
    "suitcase": lambda ctx: draw_suitcase(ctx, 1.0),
}


# ---------------------------------------------------------------------------
# TOM
# ---------------------------------------------------------------------------
class Tom(Biped):
    name = "tom"
    FUR = hexc("#6E87A3")
    FUR_D = hexc("#546C87")
    WHITE = hexc("#F7F7F5")
    PINK = hexc("#EA9AA6")
    SCLERA = hexc("#FAF3C0")
    IRIS = hexc("#3D8B58")
    NOSE = hexc("#282328")
    hip_y = -210.0
    sit_drop = 128.0
    shoulder = (60.0, -402.0)
    l_upper, l_fore = 88.0, 84.0
    arm_w = 30.0
    arm_col = FUR
    neck = (0.0, -412.0)
    hand_r_px = 21.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=12.0, arm_l_el=-8.0, arm_r_sh=12.0, arm_r_el=-8.0,
            hand_l="open", hand_r="open", bump=0.0, tail_wag=0.0,
        ))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=12, arm_l_el=-8, arm_r_sh=12, arm_r_el=-8,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
                          head_tilt=0, head_dy=0, legs_hidden=False, bump=0.0)
        P["sit"] = dict(P["stand"], sit=1.0)
        P["chase"] = dict(sit=0.0, lean=16, arm_l_tgt=(-112, -410), arm_r_tgt=(178, -392),
                          hand_l="open", hand_r="open", leg_l_hip=-24, leg_r_hip=28, leg_l_knee=22,
                          leg_r_knee=16, head_tilt=-6, prop_l=None, prop_r=None, prop_mid=None, bump=0.0)
        P["set_trap"] = dict(sit=0.0, lean=20, arm_l_tgt=(-58, -260), arm_r_tgt=(92, -255),
                             prop_r="mousetrap", prop_r_rot=0, prop_l=None, prop_mid=None, head_tilt=12)
        P["swing_broom"] = dict(sit=0.0, lean=-8, arm_l_tgt=(-120, -485), arm_r_tgt=(-68, -460),
                                prop_r="broom", prop_r_rot=-38, prop_l=None, prop_mid=None, head_tilt=-4)
        P["slam_broom"] = dict(sit=0.0, lean=20, arm_l_tgt=(115, -345), arm_r_tgt=(155, -365),
                               prop_r="broom", prop_r_rot=45, prop_l=None, prop_mid=None, head_tilt=8)
        P["bonk_sit"] = dict(sit=1.0, lean=-6, arm_l_tgt=(-82, -255), arm_r_tgt=None,
                             arm_r_sh=148, arm_r_el=74, prop_l=None, prop_r=None, prop_mid=None, head_tilt=-10, bump=1.0)
        P["rub_head"] = dict(sit=1.0, lean=0, arm_l_tgt=(-78, -245), arm_r_tgt=None,
                             arm_r_sh=152, arm_r_el=70, prop_l=None, prop_r=None, prop_mid=None, head_tilt=8, bump=1.0)
        P["trip_miss"] = dict(sit=0.0, lean=32, arm_l_tgt=(-140, -460), arm_r_tgt=(150, -455),
                              leg_l_hip=-30, leg_r_hip=36, leg_l_knee=30, leg_r_knee=24,
                              prop_l=None, prop_r=None, prop_mid=None, head_tilt=10)
        P["window_cry"] = dict(sit=1.0, lean=6, arm_l_tgt=(-36, -270), arm_r_tgt=(36, -270),
                               prop_l=None, prop_r=None, prop_mid=None, head_tilt=10, bump=0.0)
        P["wipe_tears"] = dict(sit=1.0, lean=0, arm_l_tgt=(-54, -465), arm_r_tgt=(54, -465),
                               prop_l=None, prop_r=None, prop_mid=None, head_tilt=4, bump=0.0)
        P["shock_up"] = dict(sit=0.0, lean=-8, arm_l_tgt=(-130, -465), arm_r_tgt=(130, -465),
                             prop_l=None, prop_r=None, prop_mid=None, head_tilt=-6, bump=0.0)
        P["kneel_gentle"] = dict(sit=1.0, lean=10, arm_l_tgt=(-70, -260), arm_r_tgt=(120, -295),
                                 prop_l=None, prop_r=None, prop_mid=None, head_tilt=8, bump=0.0)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            # sitting on tatami/kitchen floor with hind cat paws tucked out front
            for side in (-1, 1):
                ellipse(ctx, side * 58, -32 + bob, 44, 34, rot=side * 0.25)
                fill_ink(ctx, self.FUR)
                ellipse(ctx, side * 66, -14 + bob, 46, 18)
                fill_ink(ctx, self.WHITE)
                for k in (-12, 6):
                    line(ctx, side * 66 + k, -4 + bob, side * 66 + k, -16 + bob, lw=2.2)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 34, -206 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 92, hip[1] + d1[1] * 92)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 94, knee[1] + d2[1] * 94)
            tube(ctx, [hip, knee, ankle], 30, self.FUR)
            ellipse(ctx, ankle[0] + side * 14, ankle[1] + 2, 46, 18)
            fill_ink(ctx, self.WHITE)
            for k in (-8, 10):
                line(ctx, ankle[0] + side * 14 + k, ankle[1] + 10, ankle[0] + side * 14 + k, ankle[1] - 4, lw=2.2)

    def draw_torso(self, ctx, st):
        # expressive tail behind body
        wag = math.sin(st.get("t", 0.0) * 3.0) * 14.0 * (0.25 + st.get("tail_wag", 0.0))
        pts = [(-20, -210), (-95, -195), (-145, -240 + wag), (-170, -320 + wag * 1.4)]
        smooth_path(ctx, pts)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        stroke(ctx, lw=20 + 2 * LW, col=INK)
        smooth_path(ctx, pts)
        stroke(ctx, lw=20, col=self.FUR)
        ellipse(ctx, -172, -324 + wag * 1.4, 15, 19, rot=-0.3)
        fill_ink(ctx, self.WHITE, lw=3.0)
        # neck bridge connecting head solidly to shoulders
        ctx.rectangle(-18, -448, 36, 40)
        fill_ink(ctx, self.FUR)
        # pear-shaped feline torso
        ctx.move_to(-46, -424)
        ctx.curve_to(-72, -395, -84, -285, -72, -205)
        ctx.curve_to(-40, -184, 40, -184, 72, -205)
        ctx.curve_to(84, -285, 72, -395, 46, -424)
        ctx.close_path()
        fill_ink(ctx, self.FUR)
        # white belly & chest patch
        ellipse(ctx, 0, -296, 46, 92)
        fill_ink(ctx, self.WHITE, lw=2.8)

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        if shape == "fist":
            ellipse(ctx, 0, 14, r * 1.05, r)
            fill_ink(ctx, self.WHITE)
            line(ctx, -8, 18, 8, 18, lw=2.2)
            return
        ellipse(ctx, side * 14, 10, 8, 13, rot=-side * 0.55)
        fill_ink(ctx, self.WHITE, lw=3.0)
        ellipse(ctx, 0, 18, r, r * 1.15)
        fill_ink(ctx, self.WHITE)
        for k in (-7, 0, 7):
            line(ctx, k, 28, k, 37, lw=2.0)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 26.0
        # tall pointed cat ears
        for side in (-1, 1):
            bx = side * 52 + turn * 8
            ctx.move_to(bx - side * 26, -158)
            ctx.curve_to(bx - side * 12, -238, bx + side * 24, -252, bx + side * 44, -242)
            ctx.curve_to(bx + side * 42, -195, bx + side * 32, -156, bx + side * 18, -138)
            ctx.close_path()
            fill_ink(ctx, self.FUR)
            ctx.move_to(bx - side * 10, -162)
            ctx.curve_to(bx + side * 2, -214, bx + side * 22, -226, bx + side * 32, -222)
            ctx.curve_to(bx + side * 28, -188, bx + side * 18, -162, bx + side * 10, -150)
            ctx.close_path()
            fill_ink(ctx, self.PINK, lw=2.4)
        # optional cartoon head bump!
        if st.get("bump", 0.0) > 0.05:
            b = st["bump"]
            ellipse(ctx, fx * 0.3, -196 - 18 * b, 28 * b, 30 * b)
            fill_ink(ctx, hexc("#F0868A"), lw=3.2)
            ellipse(ctx, fx * 0.3 - 8 * b, -206 - 18 * b, 8 * b, 5 * b, rot=-0.4)
            fill_only(ctx, (1, 1, 1), 0.7)
        # head silhouette with cheek fur tufts
        ctx.move_to(-88 + turn * 6, -124)
        ctx.curve_to(-94, -188, -50, -206, 0 + turn * 6, -206)
        ctx.curve_to(50, -206, 94, -188, 88 + turn * 6, -124)
        # right cheek tuft
        ctx.line_to(110 + turn * 6, -104)
        ctx.line_to(92 + turn * 6, -90)
        ctx.line_to(104 + turn * 6, -72)
        ctx.curve_to(78, -32, 42, -16, 0 + turn * 6, -16)
        # left cheek tuft
        ctx.curve_to(-42, -16, -78, -32, -104 + turn * 6, -72)
        ctx.line_to(-92 + turn * 6, -90)
        ctx.line_to(-110 + turn * 6, -104)
        ctx.close_path()
        fill_ink(ctx, self.FUR)
        # white muzzle + snout bridge up between eyes
        ctx.move_to(fx - 70, -64)
        ctx.curve_to(fx - 76, -98, fx - 38, -108, fx - 14, -108)
        ctx.line_to(fx - 10, -168)
        ctx.curve_to(fx, -178, fx, -178, fx + 10, -168)
        ctx.line_to(fx + 14, -108)
        ctx.curve_to(fx + 38, -108, fx + 76, -98, fx + 70, -64)
        ctx.curve_to(fx + 66, -20, fx + 28, -14, fx, -16)
        ctx.curve_to(fx - 28, -14, fx - 66, -20, fx - 70, -64)
        ctx.close_path()
        fill_ink(ctx, self.WHITE, lw=2.8)
        # eyes
        self._eyes(ctx, st, fx)
        # mouth
        self._mouth(ctx, st, fx)
        # cat nose
        nx, ny = fx, -94
        ctx.move_to(nx - 16, ny - 6)
        ctx.curve_to(nx - 16, ny - 16, nx + 16, ny - 16, nx + 16, ny - 6)
        ctx.curve_to(nx + 12, ny + 8, nx + 4, ny + 12, nx, ny + 12)
        ctx.curve_to(nx - 4, ny + 12, nx - 12, ny + 8, nx - 16, ny - 6)
        ctx.close_path()
        fill_ink(ctx, self.NOSE, lw=2.4)
        ellipse(ctx, nx - 5, ny - 6, 5, 3)
        fill_only(ctx, (1, 1, 1), 0.7)
        # whiskers
        for side in (-1, 1):
            k = 1.0 - 0.3 * max(0.0, turn * side)
            for y0, y1 in ((-76, -88), (-66, -66), (-56, -42)):
                line(ctx, fx + side * 44, y0, fx + side * (44 + 78 * k), y1, lw=2.6)
        blush(ctx, fx - 64, -56, 18, 9, st["blush"])
        blush(ctx, fx + 64, -56, 18, 9, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 36, -110, -110 + 160 * st["tears"], 16, st.get("t", 0),
                            alpha=min(1, st["tears"] * 1.5))
        sweat_drop(ctx, 114, -182, 13, st["sweat"])

    def _eyes(self, ctx, st, fx):
        eo, shape = st["eye_open"], st["eyes"]
        for side in (-1, 1):
            cx, cy, rx, ry = fx + side * 35, -138, 28, 38
            if shape == "happy":
                ctx.move_to(cx - 20, cy + 8)
                ctx.curve_to(cx - 8, cy - 16, cx + 8, cy - 16, cx + 20, cy + 8)
                stroke(ctx, lw=4.8)
            elif shape in ("sad_closed", "sleep"):
                ctx.move_to(cx - 20, cy - 2)
                ctx.curve_to(cx - 8, cy + 12, cx + 8, cy + 12, cx + 20, cy - 2)
                stroke(ctx, lw=4.5)
            elif eo < 0.14:
                line(ctx, cx - 20, cy + 12, cx + 20, cy + 12, lw=4.0)
            else:
                ery = ry * max(0.0, eo)
                ecy = cy + (ry - ery)
                ellipse(ctx, cx, ecy, rx, ery)
                fill_ink(ctx, self.SCLERA)
                ps = st["pupil_s"] * (1.0 + 0.25 * st["shine"])
                px = cx + st["pupil_x"] * rx * 0.42 - side * 4
                py = ecy + 4 + st["pupil_y"] * ery * 0.42
                ctx.save()
                ellipse(ctx, cx, ecy, rx - 2, ery - 2)
                ctx.clip()
                ellipse(ctx, px, py, 13 * ps, 16 * ps)
                fill_only(ctx, self.IRIS)
                ellipse(ctx, px, py, 7.5 * ps, 10.5 * ps)
                fill_only(ctx, INK)
                if st["shine"] > 0.05:
                    ellipse(ctx, px - 3 * ps, py - 4 * ps, 3.4 * ps, 4.0 * ps)
                    fill_only(ctx, (1, 1, 1), min(1, st["shine"] * 1.2))
                if st["lid"] > 0.02:
                    br = st["brow"]
                    iy = ecy - ery + ery * 2 * st["lid"] * (1.0 - 0.55 * br)
                    oy = ecy - ery + ery * 2 * st["lid"] * (1.0 + 0.55 * br)
                    ix, ox = cx - side * rx, cx + side * rx
                    ctx.move_to(ix, ecy - ery - 4)
                    ctx.line_to(ix, iy)
                    ctx.line_to(ox, oy)
                    ctx.line_to(ox, ecy - ery - 4)
                    ctx.close_path()
                    fill_only(ctx, self.FUR)
                    line(ctx, ix, iy, ox, oy, lw=3.2)
                ctx.restore()
                ellipse(ctx, cx, ecy, rx, ery)
                stroke(ctx, lw=LW)
            # thick dark cat eyebrows
            br = st["brow"]
            by = cy - ry - 8
            line(ctx, cx - side * 22, by - 11 * br, cx + side * 22, by + 9 * br, lw=5.2)

    def _mouth(self, ctx, st, mx):
        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "smile_closed", "frown", "wavy"):
            m = "talk"
        red, tongue = hexc("#C93A34"), hexc("#F27F7A")
        y = -50
        if m in ("smile", "grin"):
            w = 50 if m == "grin" else 42
            h = 34 if m == "grin" else 26
            ctx.move_to(mx - w, y - 8)
            ctx.curve_to(mx - 18, y + 4, mx + 18, y + 4, mx + w, y - 8)
            ctx.curve_to(mx + w * 0.8, y + h, mx - w * 0.8, y + h, mx - w, y - 8)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.0)
            ellipse(ctx, mx, y + h * 0.55, w * 0.45, h * 0.25)
            fill_only(ctx, tongue)
        elif m == "smile_closed":
            ctx.move_to(mx - 36, y - 6)
            ctx.curve_to(mx - 16, y + 10, mx, y + 6, mx, y - 2)
            ctx.curve_to(mx, y + 6, mx + 16, y + 10, mx + 36, y - 6)
            stroke(ctx, lw=3.4)
        elif m == "frown":
            ctx.move_to(mx - 28, y + 8)
            ctx.curve_to(mx - 10, y - 8, mx + 10, y - 8, mx + 28, y + 8)
            stroke(ctx, lw=3.4)
        elif m == "wavy":
            pts = [(mx - 32 + i * 8, y + (4 if i % 2 else -4)) for i in range(9)]
            smooth_path(ctx, pts)
            stroke(ctx, lw=3.2)
        elif m == "o":
            ellipse(ctx, mx, y + 2, 16, 20)
            fill_ink(ctx, red, lw=3.0)
        elif m == "cry":
            ctx.move_to(mx - 38, y - 10)
            ctx.line_to(mx + 38, y - 10)
            ctx.curve_to(mx + 30, y + 32, mx - 30, y + 32, mx - 38, y - 10)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.0)
        elif m == "talk":
            ellipse(ctx, mx, y + 2, 22, 5 + 16 * talk)
            fill_ink(ctx, red, lw=3.0)
        else:
            line(ctx, mx - 24, y, mx + 24, y, lw=3.2)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# JERRY
# ---------------------------------------------------------------------------
class Jerry(Biped):
    name = "jerry"
    FUR = hexc("#BA753C")
    CREAM = hexc("#F4D7B0")
    PINK = hexc("#F29BA5")
    NOSE = hexc("#2B1A14")
    hip_y = -76.0
    sit_drop = 42.0
    shoulder = (34.0, -148.0)
    l_upper, l_fore = 36.0, 34.0
    arm_w = 17.0
    arm_col = FUR
    neck = (0.0, -162.0)
    hand_r_px = 11.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=14.0, arm_l_el=-8.0, arm_r_sh=14.0, arm_r_el=-8.0,
                                  hand_l="open", hand_r="open"))
        self.exprs["taunt"] = dict(self.exprs["laugh"], eyes="happy", mouth="tongue", blush=0.4)
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=14, arm_l_el=-8, arm_r_sh=14, arm_r_el=-8,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
                          head_tilt=0, head_dy=0, legs_hidden=False)
        P["sit"] = dict(P["stand"], sit=1.0)
        P["peek"] = dict(P["stand"], lean=16, arm_l_tgt=(-26, -120), arm_r_tgt=(56, -135), head_tilt=8)
        P["hold_cheese"] = dict(P["stand"], arm_l_tgt=(-22, -132), arm_r_tgt=(22, -132), prop_mid="cheese")
        P["run_cheese"] = dict(P["stand"], lean=14, arm_l_tgt=(-24, -144), arm_r_tgt=(24, -144),
                               prop_mid="cheese", leg_l_hip=-24, leg_r_hip=26)
        P["taunt"] = dict(P["stand"], lean=-6, arm_l_tgt=(-54, -118), arm_r_tgt=(62, -172),
                          prop_l="cheese_small", prop_r=None, prop_mid=None, head_tilt=-10)
        P["shock"] = dict(P["stand"], lean=-6, arm_l_tgt=(-56, -196), arm_r_tgt=(56, -196))
        P["tap_nose"] = dict(P["stand"], lean=12, arm_l_tgt=(-36, -110), arm_r_tgt=(76, -210), head_tilt=-8)
        P["run_away"] = dict(P["stand"], lean=18, arm_l_tgt=(-54, -145), arm_r_tgt=(58, -165),
                             leg_l_hip=-26, leg_r_hip=28)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            for side in (-1, 1):
                ellipse(ctx, side * 26, -10 + bob, 26, 11)
                fill_ink(ctx, self.FUR)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 16, -72 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            ankle = (hip[0] + d1[0] * 60, hip[1] + d1[1] * 60)
            tube(ctx, [hip, ankle], 16, self.FUR)
            ellipse(ctx, ankle[0] + side * 9, ankle[1] + 2, 26, 10)
            fill_ink(ctx, self.FUR)

    def draw_torso(self, ctx, st):
        # thin curved mouse tail
        wag = math.sin(st.get("t", 0.0) * 4.0) * 10.0
        pts = [(-12, -74), (-56, -66), (-86, -98 + wag), (-98, -142 + wag)]
        smooth_path(ctx, pts)
        stroke(ctx, lw=8 + 2 * 2.6, col=INK)
        smooth_path(ctx, pts)
        stroke(ctx, lw=8, col=self.FUR)
        # neck bridge + cute plump body
        ctx.rectangle(-10, -174, 20, 22)
        fill_ink(ctx, self.FUR, lw=2.6)
        ellipse(ctx, 0, -116, 40, 52)
        fill_ink(ctx, self.FUR)
        ellipse(ctx, 0, -112, 26, 36)
        fill_ink(ctx, self.CREAM, lw=2.4)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 10, self.hand_r_px, self.hand_r_px * 1.1)
        fill_ink(ctx, self.FUR, lw=3.0)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 16.0
        # HUGE unmistakable round Jerry ears!
        for side in (-1, 1):
            ex, ey = side * 58 + turn * 6, -96
            ellipse(ctx, ex, ey, 42, 46, rot=side * 0.25)
            fill_ink(ctx, self.FUR)
            ellipse(ctx, ex - side * 2, ey + 2, 28, 32, rot=side * 0.25)
            fill_ink(ctx, self.PINK, lw=2.4)
        # head
        ellipse(ctx, turn * 4, -56, 54, 52)
        fill_ink(ctx, self.FUR)
        # tan muzzle / cheeks
        ellipse(ctx, fx, -36, 42, 28)
        fill_ink(ctx, self.CREAM, lw=2.4)
        # eyes
        eo, shape = st["eye_open"], st["eyes"]
        for side in (-1, 1):
            cx, cy, rx, ry = fx + side * 20, -68, 17, 23
            if shape == "happy":
                ctx.move_to(cx - 12, cy + 5)
                ctx.curve_to(cx - 5, cy - 10, cx + 5, cy - 10, cx + 12, cy + 5)
                stroke(ctx, lw=3.6)
            elif shape in ("sad_closed", "sleep"):
                ctx.move_to(cx - 12, cy - 2)
                ctx.curve_to(cx - 5, cy + 8, cx + 5, cy + 8, cx + 12, cy - 2)
                stroke(ctx, lw=3.6)
            elif eo < 0.15:
                line(ctx, cx - 12, cy + 6, cx + 12, cy + 6, lw=3.2)
            else:
                ery = ry * max(0.0, eo)
                ecy = cy + (ry - ery)
                ellipse(ctx, cx, ecy, rx, ery)
                fill_ink(ctx, (1, 1, 1), lw=3.0)
                ps = st["pupil_s"] * (1.0 + 0.25 * st["shine"])
                px = cx + st["pupil_x"] * 7 - side * 2
                py = ecy + 3 + st["pupil_y"] * 8
                ctx.save()
                ellipse(ctx, cx, ecy, rx - 1.5, ery - 1.5)
                ctx.clip()
                ellipse(ctx, px, py, 6.2 * ps, 8.2 * ps)
                fill_only(ctx, INK)
                if st["shine"] > 0.05:
                    ellipse(ctx, px - 2 * ps, py - 3 * ps, 2.5 * ps, 3.0 * ps)
                    fill_only(ctx, (1, 1, 1), min(1, st["shine"] * 1.2))
                if st["lid"] > 0.02:
                    br = st["brow"]
                    iy = ecy - ery + ery * 2 * st["lid"] * (1 - 0.55 * br)
                    oy = ecy - ery + ery * 2 * st["lid"] * (1 + 0.55 * br)
                    ix, ox = cx - side * rx, cx + side * rx
                    ctx.move_to(ix, ecy - ery - 3)
                    ctx.line_to(ix, iy)
                    ctx.line_to(ox, oy)
                    ctx.line_to(ox, ecy - ery - 3)
                    ctx.close_path()
                    fill_only(ctx, self.FUR)
                    line(ctx, ix, iy, ox, oy, lw=2.6)
                ctx.restore()
                ellipse(ctx, cx, ecy, rx, ery)
                stroke(ctx, lw=3.0)
            br = st["brow"]
            line(ctx, cx - side * 12, cy - ry - 5 - 6 * br, cx + side * 12, cy - ry - 5 + 5 * br, lw=3.2)
        # mouth
        m = st["mouth"]
        red, tongue = hexc("#D63E38"), hexc("#F4858A")
        y = -28
        if m == "tongue":
            ctx.move_to(fx - 20, y - 4)
            ctx.curve_to(fx - 6, y + 4, fx + 6, y + 4, fx + 20, y - 4)
            ctx.curve_to(fx + 14, y + 14, fx - 14, y + 14, fx - 20, y - 4)
            ctx.close_path()
            fill_ink(ctx, red, lw=2.6)
            # cheeky sticking-out pink tongue!
            ctx.move_to(fx - 8, y + 2)
            ctx.curve_to(fx - 12, y + 24, fx + 12, y + 24, fx + 8, y + 2)
            ctx.close_path()
            fill_ink(ctx, tongue, lw=2.4)
            line(ctx, fx, y + 4, fx, y + 16, lw=1.8)
        elif m in ("smile", "grin"):
            ctx.move_to(fx - 22, y - 4)
            ctx.curve_to(fx - 8, y + 2, fx + 8, y + 2, fx + 22, y - 4)
            ctx.curve_to(fx + 16, y + 18, fx - 16, y + 18, fx - 22, y - 4)
            ctx.close_path()
            fill_ink(ctx, red, lw=2.6)
        elif m == "smile_closed":
            ctx.move_to(fx - 16, y - 2)
            ctx.curve_to(fx - 5, y + 8, fx + 5, y + 8, fx + 16, y - 2)
            stroke(ctx, lw=2.8)
        elif m == "o":
            ellipse(ctx, fx, y + 2, 9, 11)
            fill_ink(ctx, red, lw=2.6)
        elif m in ("wavy", "frown"):
            ctx.move_to(fx - 14, y + 5)
            ctx.curve_to(fx - 4, y - 4, fx + 4, y - 4, fx + 14, y + 5)
            stroke(ctx, lw=2.8)
        else:
            line(ctx, fx - 12, y, fx + 12, y, lw=2.8)
        # tiny nose + whiskers
        ellipse(ctx, fx, -46, 9, 7)
        fill_ink(ctx, self.NOSE, lw=2.0)
        for side in (-1, 1):
            for y0, y1 in ((-40, -48), (-34, -30)):
                line(ctx, fx + side * 26, y0, fx + side * 60, y1, lw=2.2)
        blush(ctx, fx - 32, -36, 10, 5, st["blush"])
        blush(ctx, fx + 32, -36, 10, 5, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 20, -48, -48 + 90 * st["tears"], 11, st.get("t", 0),
                            alpha=min(1, st["tears"] * 1.5))
        sweat_drop(ctx, 56, -108, 9, st["sweat"])

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# CLASSIC TOM & JERRY OWNER (waist-down skirt, apron, stockings, slippers, pointing hand!)
# ---------------------------------------------------------------------------
class OwnerLegs(Biped):
    name = "owner_legs"
    SKIRT = hexc("#D9A84E")
    APRON = hexc("#FAF6EC")
    SOCK = hexc("#EED9C4")
    SHOE = hexc("#7A3E36")
    SKIN = hexc("#E2AE84")

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(point_ang=12.0, tap_foot=0.0))
        self.poses = {
            "stand": dict(point_ang=18.0, tap_foot=0.0),
            "scold_point": dict(point_ang=-6.0, tap_foot=1.0),
            "point_door": dict(point_ang=-24.0, tap_foot=0.4),
        }

    def draw_local(self, ctx, st):
        t = st.get("t", 0.0)
        tap = math.sin(t * 9.0) * 8.0 * st.get("tap_foot", 0.0)
        # stockings & house slippers
        for side in (-1, 1):
            lx = side * 44
            ctx.rectangle(lx - 22, -260, 44, 240)
            fill_ink(ctx, self.SOCK)
            ty = tap if side == 1 else 0.0
            ellipse(ctx, lx + side * 22, -16 + ty, 58, 22)
            fill_ink(ctx, self.SHOE)
        # flared house dress extending above frame edge
        ctx.move_to(-150, -250)
        ctx.curve_to(-135, -520, -105, -760, -100, -960)
        ctx.line_to(100, -960)
        ctx.curve_to(105, -760, 135, -520, 150, -250)
        ctx.curve_to(60, -230, -60, -230, -150, -250)
        ctx.close_path()
        fill_ink(ctx, self.SKIRT)
        # white apron
        ctx.move_to(-88, -280)
        ctx.curve_to(-82, -490, -70, -660, -64, -760)
        ctx.line_to(64, -760)
        ctx.curve_to(70, -660, 82, -490, 88, -280)
        ctx.curve_to(35, -262, -35, -262, -88, -280)
        ctx.close_path()
        fill_ink(ctx, self.APRON)
        # stern pointing arm sweeping down from upper torso toward the door/Tom
        ctx.save()
        ctx.translate(64, -720)
        ctx.rotate(math.radians(st.get("point_ang", -8.0)))
        tube(ctx, [(0, 0), (145, 72), (245, 58)], 38, self.SKIN)
        # pointing finger + curled fist
        ellipse(ctx, 256, 62, 24, 20)
        fill_ink(ctx, self.SKIN)
        ctx.move_to(266, 52)
        ctx.line_to(318, 46)
        stroke(ctx, lw=15 + 2 * LW, col=INK)
        ctx.move_to(266, 52)
        ctx.line_to(318, 46)
        stroke(ctx, lw=15, col=self.SKIN)
        ctx.restore()
