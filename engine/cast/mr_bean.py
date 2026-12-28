#!/usr/bin/env python3
"""
engine/cast/mr_bean.py — Procedural on-model Mr. Bean (Animated Series silhouette), Teddy, and props.
"""
from __future__ import annotations

import math

from toon_cast import Biped
from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, limb_dir,
                      line, smooth_path, stroke, sweat_drop, tear_stream, tube)


# ---------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------
def draw_cake(ctx, s: float = 1.25, lit: bool = True, sliced: bool = False):
    ctx.save()
    ctx.scale(s, s)
    sponge, frost, berry = hexc("#F2C679"), hexc("#FFF9F0"), hexc("#E24B5B")
    if sliced:
        # single triangular slice of cake on a tiny plate!
        ellipse(ctx, 0, 14, 48, 12)
        fill_ink(ctx, (1, 1, 1), lw=2.6)
        ctx.move_to(-32, 10)
        ctx.line_to(32, 6)
        ctx.line_to(32, -24)
        ctx.line_to(-32, -16)
        ctx.close_path()
        fill_ink(ctx, sponge, lw=2.8)
        line(ctx, -30, -3, 30, -9, lw=5.5, col=berry)
        ctx.move_to(-34, -16)
        ctx.line_to(34, -24)
        ctx.line_to(8, -36)
        ctx.close_path()
        fill_ink(ctx, frost, lw=2.8)
        ellipse(ctx, 4, -34, 7, 7)
        fill_ink(ctx, berry, lw=2.2)
        ctx.restore()
        return
    # whole miniature birthday cake
    ctx.move_to(-44, -26)
    ctx.line_to(-44, 14)
    ctx.curve_to(-26, 26, 26, 26, 44, 14)
    ctx.line_to(44, -26)
    ctx.close_path()
    fill_ink(ctx, sponge, lw=3.0)
    # jam stripe
    ctx.move_to(-42, -5)
    ctx.curve_to(-20, 4, 20, 4, 42, -5)
    stroke(ctx, lw=5.0, col=berry)
    # frosting cap with drips
    ctx.move_to(-46, -24)
    ctx.curve_to(-46, -42, 46, -42, 46, -24)
    ctx.line_to(44, -14)
    ctx.curve_to(34, -6, 26, -18, 16, -12)
    ctx.curve_to(6, -4, -4, -18, -14, -12)
    ctx.curve_to(-24, -4, -34, -18, -44, -14)
    ctx.close_path()
    fill_ink(ctx, frost, lw=2.8)
    # candle
    ctx.rectangle(-5, -66, 10, 34)
    fill_ink(ctx, hexc("#5FAEE8"), lw=2.4)
    for yy in (-58, -48, -38):
        line(ctx, -4, yy, 4, yy - 3, lw=2.4, col=(1, 1, 1))
    line(ctx, 0, -66, 0, -72, lw=2.2)
    if lit:
        # bright candle flame!
        ctx.move_to(0, -100)
        ctx.curve_to(13, -84, 11, -72, 0, -70)
        ctx.curve_to(-11, -72, -13, -84, 0, -100)
        ctx.close_path()
        fill_ink(ctx, hexc("#FFBA30"), lw=2.2, ink=hexc("#D46218"))
        ellipse(ctx, 0, -80, 4.5, 8)
        fill_only(ctx, hexc("#FFF6B8"))
    else:
        # wisp of smoke
        ctx.move_to(0, -74)
        ctx.curve_to(10, -86, -8, -98, 4, -112)
        stroke(ctx, lw=2.4, col=hexc("#9FA4B0"), alpha=0.8)
    ctx.restore()


def draw_card(ctx, s: float = 1.35, open_card: bool = False):
    ctx.save()
    ctx.scale(s, s)
    if not open_card:
        ctx.rectangle(-38, -24, 76, 48)
        fill_ink(ctx, hexc("#FAF4E1"), lw=2.8)
        ctx.move_to(-38, -24)
        ctx.line_to(0, 4)
        ctx.line_to(38, -24)
        stroke(ctx, lw=2.4)
        ellipse(ctx, 0, 3, 7, 7)
        fill_ink(ctx, hexc("#D63C3E"), lw=1.8)
    else:
        # open folded birthday card
        ctx.move_to(-46, -32)
        ctx.line_to(0, -24)
        ctx.line_to(46, -32)
        ctx.line_to(46, 26)
        ctx.line_to(0, 34)
        ctx.line_to(-46, 26)
        ctx.close_path()
        fill_ink(ctx, hexc("#FFF8E8"), lw=2.8)
        line(ctx, 0, -24, 0, 34, lw=2.2)
        # little red heart on left page, squiggle lines on right
        ellipse(ctx, -23, -2, 10, 10)
        fill_ink(ctx, hexc("#E0454C"), lw=2.0)
        for yy in (-10, 0, 10):
            line(ctx, 10, yy, 36, yy - 2, lw=2.4, col=hexc("#4D423A"))
    ctx.restore()


def draw_teacup(ctx, s: float = 1.25):
    ctx.save()
    ctx.scale(s, s)
    # handle
    ctx.move_to(22, -10)
    ctx.curve_to(40, -12, 40, 12, 20, 10)
    stroke(ctx, lw=5.5, col=INK)
    ctx.move_to(22, -10)
    ctx.curve_to(38, -12, 38, 12, 20, 10)
    stroke(ctx, lw=2.8, col=(1, 1, 1))
    # cup body
    ctx.move_to(-24, -18)
    ctx.line_to(24, -18)
    ctx.curve_to(24, 16, 14, 22, 0, 22)
    ctx.curve_to(-14, 22, -24, 16, -24, -18)
    ctx.close_path()
    fill_ink(ctx, hexc("#FCFBF6"), lw=2.8)
    ellipse(ctx, 0, -18, 24, 6)
    fill_ink(ctx, hexc("#9E5E2E"), lw=2.2)
    line(ctx, -18, -4, 18, -4, lw=2.6, col=hexc("#4B8AC4"))
    ctx.restore()


def draw_match(ctx, s: float = 1.3):
    ctx.save()
    ctx.scale(s, s)
    ctx.rectangle(-28, -3, 52, 6)
    fill_ink(ctx, hexc("#E4BE84"), lw=2.2)
    ellipse(ctx, 26, 0, 6, 5)
    fill_ink(ctx, hexc("#C6382E"), lw=2.0)
    ctx.move_to(28, -28)
    ctx.curve_to(40, -14, 38, -2, 28, 0)
    ctx.curve_to(18, -2, 16, -14, 28, -28)
    ctx.close_path()
    fill_ink(ctx, hexc("#FFBA30"), lw=2.0, ink=hexc("#D46218"))
    ctx.restore()


def draw_teddy_figure(ctx, s: float = 1.0, tilt: float = 0.0, cup: bool = False, held: bool = False):
    """Reusable Teddy drawing (used both by the Teddy actor AND as a held prop!)."""
    ctx.save()
    if held:
        ctx.translate(0, 72 * s)
    ctx.scale(s, s)
    if tilt:
        ctx.translate(0, -82)
        ctx.rotate(math.radians(tilt))
        ctx.translate(0, 82)
    knit, muzzle, pad = hexc("#623B24"), hexc("#8D5D3C"), hexc("#C9A27C")
    # stubby knitted legs
    for side in (-1, 1):
        ellipse(ctx, side * 26, -18, 22, 18, rot=side * 0.2)
        fill_ink(ctx, knit, lw=3.0)
        ellipse(ctx, side * 28, -16, 10, 9)
        fill_ink(ctx, pad, lw=2.0)
    # body
    ellipse(ctx, 0, -68, 36, 46)
    fill_ink(ctx, knit, lw=3.2)
    line(ctx, 0, -104, 0, -34, lw=2.0, col=hexc("#432515"))
    # floppy knitted arms
    for side in (-1, 1):
        ellipse(ctx, side * 44, -76, 22, 13, rot=side * 0.55)
        fill_ink(ctx, knit, lw=3.0)
        ellipse(ctx, side * 56, -68, 8, 8)
        fill_ink(ctx, pad, lw=2.0)
    if cup:
        ctx.save()
        ctx.translate(-64, -76)
        draw_teacup(ctx, 0.72)
        ctx.restore()
    # round ears
    for side in (-1, 1):
        ellipse(ctx, side * 34, -158, 16, 16)
        fill_ink(ctx, knit, lw=3.0)
        ellipse(ctx, side * 34, -158, 8, 8)
        fill_only(ctx, pad)
    # head
    ellipse(ctx, 0, -134, 42, 38)
    fill_ink(ctx, knit, lw=3.2)
    ellipse(ctx, 0, -122, 20, 14)
    fill_ink(ctx, muzzle, lw=2.4)
    # shiny white button eyes with X-stitch (the #1 Teddy signature!)
    for side in (-1, 1):
        bx, by = side * 16, -140
        ellipse(ctx, bx, by, 10, 10)
        fill_ink(ctx, hexc("#F6F1E6"), lw=2.4)
        line(ctx, bx - 4, by - 4, bx + 4, by + 4, lw=2.0)
        line(ctx, bx + 4, by - 4, bx - 4, by + 4, lw=2.0)
    # stitched nose & little smile
    ellipse(ctx, 0, -126, 7, 5)
    fill_ink(ctx, hexc("#2A1810"), lw=1.8)
    ctx.move_to(-8, -116)
    ctx.curve_to(-3, -110, 3, -110, 8, -116)
    stroke(ctx, lw=2.2)
    ctx.restore()


BEAN_PROPS = {
    "cake_lit": lambda ctx: draw_cake(ctx, 1.2, lit=True),
    "cake_out": lambda ctx: draw_cake(ctx, 1.2, lit=False),
    "cake_slice": lambda ctx: draw_cake(ctx, 1.2, sliced=True),
    "card_closed": lambda ctx: draw_card(ctx, 1.35, open_card=False),
    "card_open": lambda ctx: draw_card(ctx, 1.35, open_card=True),
    "teacup": lambda ctx: draw_teacup(ctx, 1.2),
    "match_lit": lambda ctx: draw_match(ctx, 1.25),
    "teddy": lambda ctx: draw_teddy_figure(ctx, 1.06, tilt=6, held=True),
}


# ---------------------------------------------------------------------------
# TEDDY ACTOR (seated on chair, lying by trash bin, or holding teacup)
# ---------------------------------------------------------------------------
class Teddy(Biped):
    name = "teddy"

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(tilt=0.0, cup=False))
        self.poses = {
            "sit": dict(tilt=0.0, cup=False),
            "slump": dict(tilt=-16.0, cup=False),
            "gutter": dict(tilt=-76.0, cup=False),
            "toast": dict(tilt=4.0, cup=True),
        }

    def draw_local(self, ctx, st):
        ctx.save()
        ctx.translate(0, st.get("bob", 0.0))
        draw_teddy_figure(ctx, 1.0, tilt=st.get("tilt", 0.0), cup=bool(st.get("cup", False)))
        ctx.restore()


# ---------------------------------------------------------------------------
# MR. BEAN
# ---------------------------------------------------------------------------
class MrBean(Biped):
    name = "mr_bean"
    SKIN = hexc("#F6CFA9")
    SKIN_D = hexc("#E4B086")
    HAIR = hexc("#3B261B")
    TWEED = hexc("#8E6A4A")
    TWEED_D = hexc("#6E4F35")
    SHIRT = hexc("#FBF9F2")
    TIE = hexc("#BC2A2F")
    PANTS = hexc("#4E453F")
    SHOE = hexc("#2B231E")
    hip_y = -270.0
    sit_drop = 178.0
    shoulder = (62.0, -488.0)
    l_upper, l_fore = 102.0, 96.0
    arm_w = 28.0
    arm_col = TWEED
    neck = (0.0, -514.0)
    hand_r_px = 18.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
                                  hand_l="open", hand_r="open", puff=0.0))
        self.exprs["blow"] = dict(self.exprs["neutral"], eyes="happy", mouth="blow", puff=1.0, blush=0.35)
        self.exprs["gasp"] = dict(self.exprs["surprised"], brow=-0.6, mouth="o", pupil_s=0.95, blush=0.25)
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
                          head_tilt=0, head_dy=0, legs_hidden=False, puff=0.0)
        P["sit"] = dict(P["stand"], sit=1.0)
        P["sit_table"] = dict(P["stand"], sit=1.0, legs_hidden=True)
        P["slide_cake"] = dict(P["sit_table"], lean=8, arm_r_sh=26, arm_r_el=52, arm_l_sh=12, arm_l_el=-18,
                               prop_r="cake_slice", prop_l=None, prop_mid=None)
        P["slice_pose"] = dict(P["sit_table"], lean=4, arm_l_sh=22, arm_l_el=-44, arm_r_sh=28, arm_r_el=-48)
        P["cheer"] = dict(P["sit_table"], arm_l_tgt=(-140, -610), arm_r_tgt=(140, -610), head_tilt=-4)
        P["blow_candle"] = dict(P["sit_table"], lean=16, arm_l_sh=18, arm_l_el=-34, arm_r_sh=18, arm_r_el=-34,
                                head_tilt=8)
        P["slump_dark"] = dict(P["sit_table"], lean=6, arm_l_sh=16, arm_l_el=-38, arm_r_sh=16, arm_r_el=-38,
                               head_tilt=12, head_dy=8)
        P["slip_card"] = dict(P["stand"], lean=14, arm_r_sh=32, arm_r_el=56, prop_r="card_closed",
                              arm_l_sh=10, arm_l_el=-12, head_tilt=6)
        P["open_card"] = dict(P["stand"], lean=-4, arm_l_tgt=(-42, -455), arm_r_tgt=(42, -455),
                              prop_mid="card_open", head_tilt=-6)
        P["hug_teddy"] = dict(P["sit_table"], lean=0, arm_l_tgt=(-36, -405), arm_r_tgt=(36, -405),
                              prop_mid="teddy", head_tilt=-7)
        P["hug_teddy_stand"] = dict(P["stand"], arm_l_tgt=(-36, -405), arm_r_tgt=(36, -405),
                                    prop_mid="teddy", head_tilt=-6)
        P["light_match"] = dict(P["sit_table"], lean=14, arm_r_sh=40, arm_r_el=72, prop_r="match_lit",
                                arm_l_sh=12, arm_l_el=-20)
        P["toast"] = dict(P["sit_table"], lean=6, arm_r_sh=36, arm_r_el=76, prop_r="teacup",
                          arm_l_sh=12, arm_l_el=-20, head_tilt=-4)
        P["drop_sit"] = dict(P["sit"], lean=-8, arm_l_sh=26, arm_l_el=-10, arm_r_sh=26, arm_r_el=-10, head_tilt=-12)
        P["kneel_reach"] = dict(P["sit"], lean=18, arm_r_sh=40, arm_r_el=38, arm_l_sh=14, arm_l_el=-18, head_tilt=14)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            for side in (-1, 1):
                tube(ctx, [(side * 24, -108 + bob), (side * 86, -42 + bob), (side * 54, -14 + bob)], 30, self.PANTS)
                ellipse(ctx, side * 66, -12 + bob, 38, 15)
                fill_ink(ctx, self.SHOE)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 26, -264 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 124, hip[1] + d1[1] * 124)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 124, knee[1] + d2[1] * 124)
            tube(ctx, [hip, knee, ankle], 28, self.PANTS)
            ellipse(ctx, ankle[0] + side * 14, ankle[1] + 4, 42, 16)
            fill_ink(ctx, self.SHOE)

    def draw_torso(self, ctx, st):
        # trousers top
        ctx.rectangle(-58, -300, 116, 48)
        fill_ink(ctx, self.PANTS)
        # neck
        ctx.rectangle(-16, -532, 32, 34)
        fill_ink(ctx, self.SKIN)
        # tweed jacket
        ctx.move_to(-52, -504)
        ctx.curve_to(-74, -496, -78, -460, -72, -390)
        ctx.line_to(-66, -286)
        ctx.curve_to(-25, -280, 25, -280, 66, -286)
        ctx.line_to(72, -390)
        ctx.curve_to(78, -460, 74, -496, 52, -504)
        ctx.close_path()
        fill_ink(ctx, self.TWEED)
        # white shirt V-front
        ctx.move_to(-28, -504)
        ctx.line_to(28, -504)
        ctx.line_to(0, -398)
        ctx.close_path()
        fill_ink(ctx, self.SHIRT, lw=2.8)
        # jacket lapels
        for side in (-1, 1):
            ctx.move_to(side * 28, -504)
            ctx.line_to(side * 50, -458)
            ctx.line_to(side * 34, -448)
            ctx.line_to(0, -398)
            ctx.close_path()
            fill_ink(ctx, self.TWEED_D, lw=2.6)
        # skinny red tie!
        ctx.move_to(-7, -494)
        ctx.line_to(7, -494)
        ctx.line_to(11, -418)
        ctx.line_to(0, -402)
        ctx.line_to(-11, -418)
        ctx.close_path()
        fill_ink(ctx, self.TIE, lw=2.4)
        # crisp collar tabs
        for side in (-1, 1):
            ctx.move_to(0, -496)
            ctx.line_to(side * 28, -514)
            ctx.line_to(side * 24, -488)
            ctx.close_path()
            fill_ink(ctx, self.SHIRT, lw=2.6)
        # jacket seam + buttons
        line(ctx, 0, -398, 0, -284, lw=2.6)
        for by in (-366, -328):
            ellipse(ctx, 12, by, 5, 5)
            fill_ink(ctx, self.TWEED_D, lw=2.0)

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        ellipse(ctx, side * 12, 8, 7, 11, rot=-side * 0.55)
        fill_ink(ctx, self.SKIN, lw=3.0)
        ellipse(ctx, 0, 16, r * 0.9, r * 1.15)
        fill_ink(ctx, self.SKIN)
        for k in (-5, 0, 5):
            line(ctx, k, 26, k, 33, lw=1.8)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 20.0
        # prominent ears
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 78 + turn * 6, -110, 18, 26, rot=side * 0.14)
            fill_ink(ctx, self.SKIN)
            line(ctx, side * 76 + turn * 6, -116, side * 80 + turn * 6, -100, lw=2.0, col=self.SKIN_D)
        # lanky oval Bean head (long chin, expressive cheeks)
        ctx.move_to(-74 + turn * 4, -124)
        ctx.curve_to(-80, -210, -44, -234, 0 + turn * 4, -234)
        ctx.curve_to(44, -234, 80, -210, 74 + turn * 4, -124)
        ctx.curve_to(72, -54, 46, -14, 0 + turn * 4, -12)
        ctx.curve_to(-46, -14, -72, -54, -74 + turn * 4, -124)
        ctx.close_path()
        fill_ink(ctx, self.SKIN)
        # parted chestnut hair with forehead dip
        ctx.move_to(-76 + turn * 4, -126)
        ctx.curve_to(-86, -206, -48, -242, 0 + turn * 4, -242)
        ctx.curve_to(52, -242, 86, -204, 76 + turn * 4, -126)
        ctx.line_to(66 + turn * 4, -158)
        ctx.curve_to(48, -196, 20, -206, -4 + fx, -190)
        ctx.curve_to(-20, -206, -52, -198, -66 + turn * 4, -158)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)
        # eyes + HUGE mobile Mr. Bean eyebrows!
        eo, shape = st["eye_open"], st["eyes"]
        for side in (-1, 1):
            cx, cy, rx, ry = fx + side * 28, -134, 21, 24
            if shape == "happy":
                ctx.move_to(cx - 16, cy + 6)
                ctx.curve_to(cx - 6, cy - 12, cx + 6, cy - 12, cx + 16, cy + 6)
                stroke(ctx, lw=4.2)
            elif shape in ("sad_closed", "sleep"):
                ctx.move_to(cx - 16, cy - 2)
                ctx.curve_to(cx - 6, cy + 10, cx + 6, cy + 10, cx + 16, cy - 2)
                stroke(ctx, lw=4.0)
            elif eo < 0.14:
                line(ctx, cx - 16, cy + 6, cx + 16, cy + 6, lw=3.8)
            else:
                ery = ry * max(0.0, eo)
                ecy = cy + (ry - ery)
                ellipse(ctx, cx, ecy, rx, ery)
                fill_ink(ctx, (1, 1, 1), lw=3.0)
                ps = st["pupil_s"] * (1 + 0.25 * st["shine"])
                px = cx + st["pupil_x"] * 9 - side * 2
                py = ecy + 2 + st["pupil_y"] * 8
                ctx.save()
                ellipse(ctx, cx, ecy, rx - 1.5, ery - 1.5)
                ctx.clip()
                ellipse(ctx, px, py, 6.8 * ps, 8.2 * ps)
                fill_only(ctx, INK)
                if st["shine"] > 0.05:
                    ellipse(ctx, px - 2.2 * ps, py - 3 * ps, 2.5 * ps, 3.0 * ps)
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
                    fill_only(ctx, self.SKIN)
                    line(ctx, ix, iy, ox, oy, lw=2.8)
                ctx.restore()
                ellipse(ctx, cx, ecy, rx, ery)
                stroke(ctx, lw=3.0)
            # iconic THICK expressive black Bean eyebrows!
            br = st["brow"]
            by = cy - ry - 11
            ctx.move_to(cx - side * 20, by - 10 * br)
            ctx.curve_to(cx, by - 8 - 4 * br, cx + side * 10, by - 4 + 4 * br, cx + side * 20, by + 9 * br)
            stroke(ctx, lw=7.5, col=self.HAIR)
        # iconic prominent Mr. Bean nose!
        nx = fx * 1.15
        ctx.move_to(nx - 6, -124)
        ctx.curve_to(nx + 20, -108, nx + 24, -84, nx + 4, -80)
        ctx.curve_to(nx - 10, -78, nx - 16, -86, nx - 12, -94)
        fill_ink(ctx, self.SKIN_D, lw=3.0)
        # mouth
        self._mouth(ctx, st, fx * 1.05)
        blush(ctx, fx - 46, -72, 16, 8, st["blush"])
        blush(ctx, fx + 46, -72, 16, 8, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 30, -112, -112 + 150 * st["tears"], 13, st.get("t", 0),
                            alpha=min(1, st["tears"] * 1.5))
        sweat_drop(ctx, 84, -182, 11, st["sweat"])

    def _mouth(self, ctx, st, mx):
        m = st["mouth"]
        red, tongue = hexc("#CC403A"), hexc("#F08A82")
        y = -50
        if m == "blow" or st.get("puff", 0.0) > 0.5:
            # puffed cheeks + tiny O blowing out the birthday candle!
            for side in (-1, 1):
                ellipse(ctx, mx + side * 38, y - 4, 22, 18)
                fill_ink(ctx, self.SKIN, lw=2.6)
            ellipse(ctx, mx, y, 8, 9)
            fill_ink(ctx, red, lw=2.6)
        elif m in ("smile", "grin"):
            w = 38 if m == "grin" else 32
            ctx.move_to(mx - w, y - 6)
            ctx.curve_to(mx - 12, y, mx + 12, y, mx + w, y - 6)
            ctx.curve_to(mx + w * 0.78, y + 26, mx - w * 0.78, y + 26, mx - w, y - 6)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.0)
            ellipse(ctx, mx, y + 12, w * 0.4, 6)
            fill_only(ctx, tongue)
        elif m == "smile_closed":
            ctx.move_to(mx - 28, y - 6)
            ctx.curve_to(mx - 10, y + 10, mx + 10, y + 10, mx + 28, y - 6)
            stroke(ctx, lw=3.4)
        elif m == "frown":
            ctx.move_to(mx - 22, y + 8)
            ctx.curve_to(mx - 8, y - 6, mx + 8, y - 6, mx + 22, y + 8)
            stroke(ctx, lw=3.4)
        elif m == "wavy":
            pts = [(mx - 24 + i * 6, y + (3.5 if i % 2 else -3.5)) for i in range(9)]
            smooth_path(ctx, pts)
            stroke(ctx, lw=3.0)
        elif m == "o":
            ellipse(ctx, mx, y + 2, 13, 17)
            fill_ink(ctx, red, lw=3.0)
        else:
            line(ctx, mx - 20, y, mx + 20, y, lw=3.2)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)
