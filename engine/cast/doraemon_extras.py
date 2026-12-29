#!/usr/bin/env python3
"""
engine/cast/doraemon_extras.py — Episode 011 props, Doraemon/Nobita Ep11 subclasses, and BullyKid rig.

Extends Doraemon & Nobita via clean subclassing (zero edits to locked toon_cast.py) and registers
Episode 011 props into toon_cast.PROPS on import.
"""
from __future__ import annotations

import math
from typing import Any, Dict

from toon_cast import PROPS, Biped, Doraemon, Nobita
from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, limb_dir,
                      line, mix, smooth_path, stroke, sweat_drop, tear_stream, tube)


# ---------------------------------------------------------------------------
# small drawing helpers
# ---------------------------------------------------------------------------
def _star4(ctx, cx: float, cy: float, r: float, fill, lw: float = 2.0, ink=INK, alpha: float = 1.0):
    ctx.move_to(cx, cy - r)
    ctx.curve_to(cx, cy, cx, cy, cx + r * 0.72, cy)
    ctx.curve_to(cx, cy, cx, cy, cx, cy + r)
    ctx.curve_to(cx, cy, cx, cy, cx - r * 0.72, cy)
    ctx.curve_to(cx, cy, cx, cy, cx, cy - r)
    ctx.close_path()
    fill_ink(ctx, fill, lw=lw, ink=ink, alpha=alpha)


def _round_rect(ctx, x: float, y: float, w: float, h: float, r: float):
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


# ---------------------------------------------------------------------------
# Episode 011 custom props
# ---------------------------------------------------------------------------
def draw_restore_pill(ctx, s: float = 1.4, glow: float = 1.0):
    """Glowing golden-pink Future Capsule ('Restore Pill') with sparkle halo."""
    ctx.save()
    ctx.scale(s, s)
    # soft radiant golden-pink halo behind capsule
    if glow > 0.01:
        g = cairo.RadialGradient(0, 0, 8, 0, 0, 62)
        g.add_color_stop_rgba(0.0, 1.0, 0.96, 0.68, 0.82 * glow)
        g.add_color_stop_rgba(0.45, 1.0, 0.68, 0.84, 0.44 * glow)
        g.add_color_stop_rgba(1.0, 1.0, 0.68, 0.84, 0.0)
        ctx.set_source(g)
        ctx.arc(0, 0, 62, 0, 2 * math.pi)
        ctx.fill()

    # angled two-tone future capsule
    ctx.save()
    ctx.rotate(math.radians(-28))
    w, r = 24.0, 16.5  # total length = 2*w + 2*r = 81 px at s=1.0
    gold, gold_hi = hexc("#FFD43B"), hexc("#FFF4A8")
    pink, pink_d = hexc("#FF5C9D"), hexc("#DC357A")

    # left golden half (arc_negative sweeps counter-clockwise outward around the left cap!)
    ctx.move_to(0, -r)
    ctx.line_to(-w, -r)
    ctx.arc_negative(-w, 0, r, -math.pi / 2, math.pi / 2)
    ctx.line_to(0, r)
    ctx.close_path()
    fill_ink(ctx, gold, lw=2.8)

    # right pink half (arc sweeps clockwise outward around the right cap!)
    ctx.move_to(0, -r)
    ctx.line_to(w, -r)
    ctx.arc(w, 0, r, -math.pi / 2, math.pi / 2)
    ctx.line_to(0, r)
    ctx.close_path()
    fill_ink(ctx, pink, lw=2.8)

    # subtle lower shading on pink half
    ctx.move_to(2, 5)
    ctx.line_to(w, 5)
    ctx.arc(w, 0, r - 2.5, 0.35, math.pi / 2)
    ctx.line_to(2, r - 2.5)
    ctx.close_path()
    fill_only(ctx, pink_d, 0.45)

    # bright center seam ring
    ctx.rectangle(-3.2, -r, 6.4, 2 * r)
    fill_ink(ctx, hexc("#FFF9E0"), lw=2.2)

    # glossy capsule highlight streaks
    ellipse(ctx, -w * 0.58, -r * 0.44, 11.0, 3.6)
    fill_only(ctx, gold_hi, 0.92)
    ellipse(ctx, w * 0.54, -r * 0.44, 10.5, 3.4)
    fill_only(ctx, (1.0, 0.88, 0.94), 0.82)
    ctx.restore()

    # crisp sparkle stars orbiting the capsule
    if glow > 0.05:
        _star4(ctx, -38, -28, 12.0, hexc("#FFF8B8"), lw=1.8, ink=hexc("#C47A18"), alpha=glow)
        _star4(ctx, 40, -24, 9.5, hexc("#FFD4E8"), lw=1.6, ink=hexc("#B83A70"), alpha=glow)
        _star4(ctx, 32, 30, 11.0, hexc("#FFF6A0"), lw=1.8, ink=hexc("#C47A18"), alpha=glow)
        ellipse(ctx, -34, 26, 3.5, 3.5)
        fill_only(ctx, (1.0, 0.96, 0.72), 0.9 * glow)
    ctx.restore()


def draw_restore_pill_crushed(ctx, s: float = 1.35):
    """Crushed golden-pink Restore Pill shards + sparkling dust puff (for crush_pill pose)."""
    ctx.save()
    ctx.scale(s, s)
    # bright golden-pink energy burst visible around & between clenched fists
    g = cairo.RadialGradient(0, 0, 6, 0, 0, 68)
    g.add_color_stop_rgba(0.0, 1.0, 0.94, 0.66, 0.85)
    g.add_color_stop_rgba(0.50, 1.0, 0.60, 0.82, 0.45)
    g.add_color_stop_rgba(1.0, 1.0, 0.60, 0.82, 0.0)
    ctx.set_source(g)
    ctx.arc(0, 0, 68, 0, 2 * math.pi)
    ctx.fill()

    # jagged cracked gold & pink capsule halves exploding upward/outward between the fists
    ctx.move_to(-26, -24)
    ctx.line_to(-8, -32)
    ctx.line_to(-2, -14)
    ctx.line_to(-14, -4)
    ctx.line_to(-28, -10)
    ctx.close_path()
    fill_ink(ctx, hexc("#FFD43B"), lw=2.4)

    ctx.move_to(26, -22)
    ctx.line_to(8, -30)
    ctx.line_to(2, -12)
    ctx.line_to(14, -2)
    ctx.line_to(28, -8)
    ctx.close_path()
    fill_ink(ctx, hexc("#FF5C9D"), lw=2.4)

    # glowing dust motes & shards pouring out above and below the squeezing fists
    for dx, dy, r, col in (
        (-28, -42, 5.2, "#FFF296"), (24, -44, 4.8, "#FF8EC0"),
        (0, -48, 5.0, "#FFD84D"), (-14, 34, 4.6, "#FFD84D"),
        (16, 36, 4.8, "#FF7AB3"), (-2, 46, 4.2, "#FFF296"),
        (4, 24, 3.8, "#FFFFFF"), (-22, 22, 3.6, "#FF8EC0"),
    ):
        ellipse(ctx, dx, dy, r, r)
        fill_ink(ctx, hexc(col), lw=1.6)
    _star4(ctx, -36, -34, 11.0, hexc("#FFF6A4"), lw=1.6, ink=hexc("#C47A18"))
    _star4(ctx, 36, -32, 10.0, hexc("#FFD0E6"), lw=1.6, ink=hexc("#B83A70"))
    for ang in (-125, -90, -55, 65, 115):
        a = math.radians(ang)
        line(ctx, math.cos(a) * 30, math.sin(a) * 30, math.cos(a) * 54, math.sin(a) * 54,
             lw=2.8, col=hexc("#FFF4B8"))
    ctx.restore()


def draw_pill_box(ctx, s: float = 1.35, open_lid: bool = True):
    """Open future-gadget blue/white medical box with bold torn 'EAR RESTORE' label & empty blister slot."""
    ctx.save()
    ctx.scale(s, s)
    white, blue, blue_d = hexc("#F8FBFF"), hexc("#2AA7E6"), hexc("#1A7CB4")
    tray, foil, hole = hexc("#DCEBF7"), hexc("#CFD9E4"), hexc("#4A576B")
    label_bg = hexc("#FFF5D6")

    if open_lid:
        # hinged open lid flipped back behind box
        ctx.move_to(-56, -18)
        ctx.line_to(-46, -64)
        ctx.line_to(46, -64)
        ctx.line_to(56, -18)
        ctx.close_path()
        fill_ink(ctx, blue, lw=2.8)
        # white inner panel of lid
        ctx.move_to(-46, -22)
        ctx.line_to(-39, -56)
        ctx.line_to(39, -56)
        ctx.line_to(46, -22)
        ctx.close_path()
        fill_ink(ctx, hexc("#E9F6FF"), lw=2.0)

        # exposed empty blister pack sticking slightly out of open box top
        ctx.move_to(-44, -18)
        ctx.line_to(-38, -48)
        ctx.line_to(38, -48)
        ctx.line_to(44, -18)
        ctx.close_path()
        fill_ink(ctx, foil, lw=2.2)
        # metallic sheen across blister foil
        line(ctx, -30, -44, -18, -22, lw=4.0, col=(1, 1, 1), alpha=0.55)
        line(ctx, 14, -44, 24, -22, lw=3.0, col=(1, 1, 1), alpha=0.45)
        # EMPTY torn capsule slot in center of blister pack!
        ellipse(ctx, 0, -33, 21, 9.5)
        fill_ink(ctx, hole, lw=2.2)
        ellipse(ctx, 0, -31, 16, 5.5)
        fill_only(ctx, hexc("#2E3848"), 0.85)
        # jagged torn silver foil flap curled beside the empty cavity
        ctx.move_to(14, -39)
        ctx.line_to(26, -45)
        ctx.line_to(28, -33)
        ctx.line_to(18, -28)
        ctx.close_path()
        fill_ink(ctx, hexc("#EEF3F8"), lw=1.8)

    # main box front body
    _round_rect(ctx, -58, -18, 116, 70, 8)
    fill_ink(ctx, white, lw=3.0)
    # top blue gadget rim & side accent strips
    ctx.rectangle(-58, -18, 116, 13)
    fill_ink(ctx, blue, lw=2.6)
    ctx.rectangle(-58, 42, 116, 10)
    fill_ink(ctx, blue_d, lw=2.2)
    # little medical future-gadget cross badge in top-left rim
    ctx.rectangle(-50, -14.5, 9, 3.2)
    ctx.rectangle(-47.1, -17.4, 3.2, 9)
    fill_only(ctx, (1, 1, 1))
    # tiny golden cat-ear icon badge in top-right rim
    ctx.move_to(40, -8)
    ctx.line_to(44, -15)
    ctx.line_to(48, -8)
    ctx.close_path()
    fill_only(ctx, hexc("#FFD43B"))

    # bold slightly torn cream label across the front face
    ctx.move_to(-50, -1)
    ctx.line_to(48, -1)
    ctx.line_to(50, 12)
    ctx.line_to(43, 19)
    ctx.line_to(49, 27)
    ctx.line_to(45, 38)
    ctx.line_to(-48, 38)
    ctx.line_to(-52, 24)
    ctx.line_to(-47, 14)
    ctx.close_path()
    fill_ink(ctx, label_bg, lw=2.2)
    # subtle red stripe along left of label
    ctx.rectangle(-48, 1, 6, 35)
    fill_only(ctx, hexc("#E43B3B"))

    # HUGE bold super-readable text: "EAR" / "RESTORE"
    ctx.select_font_face("Helvetica", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_source_rgb(*hexc("#C8232C"))
    ctx.set_font_size(17.5)
    xb1, _, tw1, _, _, _ = ctx.text_extents("EAR")
    ctx.move_to(3 - tw1 / 2 - xb1, 15.5)
    ctx.show_text("EAR")

    ctx.set_source_rgb(*hexc("#1B2D48"))
    ctx.set_font_size(15.5)
    xb2, _, tw2, _, _, _ = ctx.text_extents("RESTORE")
    ctx.move_to(3 - tw2 / 2 - xb2, 33.0)
    ctx.show_text("RESTORE")
    ctx.restore()


def draw_zero_test(ctx, s: float = 1.35, grip_bottom: bool = True):
    """Iconic Nobita math test paper with giant bold red '0' and red X marks."""
    ctx.save()
    ctx.scale(s, s)
    if grip_bottom:
        # shift upward so holding hand grips the lower edge, leaving the giant red '0' 100% clear!
        ctx.translate(0, -38)
    paper, paper_d = hexc("#FFFDF4"), hexc("#EAE2CC")
    red = hexc("#E02626")
    pencil = hexc("#6E7480")

    # slightly crooked/wavy paper silhouette
    ctx.move_to(-44, -56)
    ctx.curve_to(-12, -59, 18, -54, 44, -57)
    ctx.curve_to(47, -18, 42, 20, 46, 56)
    ctx.curve_to(14, 59, -18, 54, -44, 57)
    ctx.curve_to(-47, 18, -42, -18, -44, -56)
    ctx.close_path()
    fill_ink(ctx, paper, lw=2.8)

    # curled top-right dog-ear corner
    ctx.move_to(30, -56)
    ctx.line_to(44, -57)
    ctx.line_to(45, -42)
    ctx.close_path()
    fill_ink(ctx, paper_d, lw=1.8)

    # Japanese test header & question grid rules
    line(ctx, -36, -42, 28, -42, lw=1.6, col=hexc("#9CA3AE"))
    line(ctx, 22, -52, 22, -42, lw=1.4, col=hexc("#9CA3AE"))
    for yy in (-4, 14, 32, 46):
        line(ctx, -36, yy, 36, yy, lw=1.4, col=hexc("#B9BFC9"))
        # faint pencil math squiggles
        line(ctx, -28, yy - 6, -4, yy - 6, lw=1.8, col=pencil, alpha=0.65)
        line(ctx, 6, yy - 6, 26, yy - 6, lw=1.8, col=pencil, alpha=0.65)

    # GIANT bold red "0" right across the top-center of the paper!
    ellipse(ctx, -6, -24, 15.5, 22.0, rot=-0.08)
    stroke(ctx, lw=6.6, col=red)
    # bold double red underline beneath the "0"
    line(ctx, -27, 2, 16, 0, lw=3.6, col=red)
    line(ctx, -24, 8, 14, 6, lw=3.2, col=red)

    # bold red teacher "X" marks over the wrong math answers below!
    for cx, cy, sz in ((-20, 22, 8.5), (16, 24, 8.5), (-14, 41, 8.0), (19, 41, 8.0)):
        line(ctx, cx - sz, cy - sz, cx + sz, cy + sz, lw=3.6, col=red)
        line(ctx, cx + sz, cy - sz, cx - sz, cy + sz, lw=3.6, col=red)
    ctx.restore()


def draw_scissors_paper(ctx, s: float = 1.35):
    """Craft scissors snipping a yellow construction-paper cat-ear cutout."""
    ctx.save()
    ctx.scale(s, s)
    yellow = hexc("#FAD634")
    yellow_d = hexc("#E2B31C")
    blade = hexc("#DDE5EE")
    blade_d = hexc("#B0BCC9")
    handle = hexc("#E84B4B")

    # yellow construction paper sheet (tilted slightly on left-center)
    ctx.save()
    ctx.translate(-14, 4)
    ctx.rotate(math.radians(-7))
    ctx.move_to(-44, -34)
    ctx.line_to(38, -32)
    ctx.line_to(42, 34)
    ctx.line_to(-42, 36)
    ctx.close_path()
    fill_ink(ctx, yellow, lw=2.8)
    # subtle folded shadow edge
    ctx.move_to(-40, 28)
    ctx.line_to(40, 26)
    ctx.line_to(42, 34)
    ctx.line_to(-42, 36)
    ctx.close_path()
    fill_only(ctx, yellow_d, 0.55)

    # dashed pencil outline of two cute cat ears drawn on the paper!
    ctx.save()
    ctx.set_dash([5.0, 4.0])
    # left cat ear outline (already cut out slightly lifted!)
    ctx.move_to(-32, 16)
    ctx.line_to(-16, -24)
    ctx.line_to(2, 16)
    ctx.close_path()
    stroke(ctx, lw=2.2, col=hexc("#7C5A16"))
    # right cat ear outline being snipped now
    ctx.move_to(6, 16)
    ctx.line_to(20, -22)
    ctx.line_to(34, 16)
    ctx.close_path()
    stroke(ctx, lw=2.2, col=hexc("#7C5A16"))
    ctx.restore()

    # cute flapping half-cut paper ear popping slightly upward
    ctx.move_to(-30, 14)
    ctx.line_to(-15, -24)
    ctx.line_to(1, 14)
    ctx.close_path()
    fill_ink(ctx, hexc("#FFE45C"), lw=2.2)
    # tiny curly paper trim scrap
    ctx.move_to(38, 12)
    ctx.curve_to(50, 20, 48, 34, 34, 38)
    stroke(ctx, lw=3.6, col=yellow_d)
    ctx.restore()

    # craft scissors entering from bottom-right, blades open around the cut line
    ctx.save()
    ctx.translate(22, 6)
    ctx.rotate(math.radians(-18))
    # lower blade
    ctx.move_to(4, -2)
    ctx.line_to(-42, -16)
    ctx.line_to(-34, -4)
    ctx.line_to(4, 4)
    ctx.close_path()
    fill_ink(ctx, blade_d, lw=2.4)
    # upper blade
    ctx.move_to(4, 4)
    ctx.line_to(-44, 10)
    ctx.line_to(-36, -1)
    ctx.line_to(4, -4)
    ctx.close_path()
    fill_ink(ctx, blade, lw=2.4)
    # metal pivot rivet
    ellipse(ctx, 2, 0, 4.2, 4.2)
    fill_ink(ctx, hexc("#7A8796"), lw=1.8)
    # bright coral-red plastic handle loops
    for hy, rot in ((-14, -0.32), (14, 0.32)):
        ctx.save()
        ctx.translate(22, hy)
        ctx.rotate(rot)
        ellipse(ctx, 0, 0, 16, 10.5)
        fill_ink(ctx, handle, lw=2.6)
        ellipse(ctx, 2, 0, 8.5, 5.2)
        fill_ink(ctx, hexc("#FFFFFF"), lw=2.0)
        ctx.restore()
    ctx.restore()
    ctx.restore()


DORA_EXTRA_PROPS = {
    "restore_pill": lambda ctx: draw_restore_pill(ctx, 1.4, glow=1.0),
    "restore_pill_crushed": lambda ctx: draw_restore_pill_crushed(ctx, 1.35),
    "pill_box": lambda ctx: draw_pill_box(ctx, 1.35, open_lid=True),
    "zero_test": lambda ctx: draw_zero_test(ctx, 1.35),
    "scissors_paper": lambda ctx: draw_scissors_paper(ctx, 1.35),
}

# Register into toon_cast.PROPS immediately on import (without editing toon_cast.py)
PROPS.update(DORA_EXTRA_PROPS)


# ---------------------------------------------------------------------------
# DORAEMON EP 11 (clean subclass of Doraemon — adds Ep11 poses + yellow_ears / yellow_body)
# ---------------------------------------------------------------------------
class DoraemonEp11(Doraemon):
    name = "doraemon_ep11"
    YELLOW = hexc("#F8CC2E")
    YELLOW_D = hexc("#DFAC16")
    EAR_INNER = hexc("#FF9C84")

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(yellow_ears=0.0, yellow_body=0.0))
        self.exprs["joy_cry"] = dict(
            self.exprs["laugh"], eyes="happy", mouth="grin", tears=1.0, blush=0.55, sob=0.45
        )
        self.exprs["awe"] = dict(
            self.exprs["surprised"], eyes="open", mouth="smile", brow=-0.2, pupil_s=1.15, shine=1.0, blush=0.2
        )
        self.exprs["resolve"] = dict(
            self.exprs["determined"], eyes="open", mouth="frown", brow=-0.85, lid=0.28, shine=0.75
        )
        P = self.poses
        # holding the glowing Restore Pill up clearly beside his face
        P["hold_pill"] = dict(
            P["stand"],
            arm_r_tgt=(172, -294),
            arm_l_tgt=(-76, -166),
            prop_r="restore_pill",
            prop_r_rot=0.0,
            prop_l=None,
            prop_mid=None,
            head_tilt=-4.0,
        )
        # clenched fists squeezing together crushing the glowing pill into golden-pink dust
        P["crush_pill"] = dict(
            P["stand"],
            arm_l_tgt=(-46, -246),
            arm_r_tgt=(46, -246),
            prop_l=None,
            prop_r=None,
            prop_mid="restore_pill_crushed",
            lean=4.0,
            head_tilt=7.0,
        )
        # looking sad toward the left / rainy window with hand near the glass
        P["peek_window"] = dict(
            P["stand"],
            arm_l_tgt=(-166, -264),
            arm_r_tgt=None,
            arm_r_sh=12.0,
            arm_r_el=-6.0,
            prop_l=None,
            prop_r=None,
            prop_mid=None,
            lean=-6.0,
            head_turn=-0.55,
            head_tilt=-5.0,
            pupil_x=-0.75,
            pupil_y=0.22,
        )
        # joyful teary arms flung wide open for the reunion hug payoff
        P["hug_cry"] = dict(
            P["stand"],
            arm_l_tgt=(-170, -276),
            arm_r_tgt=(170, -276),
            prop_l=None,
            prop_r=None,
            prop_mid=None,
            lean=-3.0,
            head_tilt=-6.0,
        )

    def _body_color(self, st: Dict[str, Any]):
        yb = clamp(st.get("yellow_body", 0.0), 0.0, 1.0)
        return mix(self.BLUE, self.YELLOW, yb) if yb > 0.01 else self.BLUE

    def draw_local(self, ctx, st):
        self._cur_body_col = self._body_color(st)
        super().draw_local(ctx, st)

    def draw_arm_tube(self, ctx, S, E, W):
        col = getattr(self, "_cur_body_col", self.BLUE)
        tube(ctx, [S, E, W], self.arm_w, col)

    def draw_legs(self, ctx, st):
        col = self._body_color(st)
        if col == self.BLUE:
            return super().draw_legs(ctx, st)
        orig = self.BLUE
        self.BLUE = col
        try:
            super().draw_legs(ctx, st)
        finally:
            self.BLUE = orig

    def draw_torso(self, ctx, st):
        col = self._body_color(st)
        if col == self.BLUE:
            return super().draw_torso(ctx, st)
        orig = self.BLUE
        self.BLUE = col
        try:
            super().draw_torso(ctx, st)
        finally:
            self.BLUE = orig

    def _draw_yellow_ears(self, ctx, st):
        ye = clamp(st.get("yellow_ears", 0.0), 0.0, 1.0)
        if ye <= 0.01:
            return
        turn = clamp(st.get("head_turn", 0.0), -1.0, 1.0)
        yb = clamp(st.get("yellow_body", 0.0), 0.0, 1.0)
        # subtle warm aura behind ears when classic blue Doraemon imagines his yellow ears
        if yb < 0.5:
            g = cairo.RadialGradient(turn * 14, -305, 20, turn * 14, -305, 195)
            g.add_color_stop_rgba(0.0, 1.0, 0.90, 0.42, 0.42 * ye * (1.0 - yb))
            g.add_color_stop_rgba(1.0, 1.0, 0.90, 0.42, 0.0)
            ctx.set_source(g)
            ctx.arc(turn * 14, -305, 195, 0, 2 * math.pi)
            ctx.fill()

        # cute golden-yellow cat ears anchored on top-left & top-right of Doraemon's round head
        # head ellipse is centered at (0, -140), rx=166, ry=160 -> top crown y=-300
        for side in (-1, 1):
            bx = side * 102.0 + turn * 18.0
            by = -256.0
            # slight foreshortening when head turns away
            sx = (0.75 + 0.25 * (1.0 + side * turn * 0.4)) * (0.25 + 0.75 * ye)
            sy = 0.25 + 0.75 * ye
            ctx.save()
            ctx.translate(bx, by)
            ctx.rotate(math.radians(side * 34.0))
            ctx.scale(sx, sy)

            # outer rounded-triangle cat ear
            ctx.move_to(-44, 18)
            ctx.curve_to(-42, -32, -16, -86, 0, -92)
            ctx.curve_to(16, -86, 42, -32, 44, 18)
            ctx.close_path()
            fill_ink(ctx, self.YELLOW, lw=LW, alpha=ye)

            # soft inner ear triangle
            ctx.move_to(-22, 4)
            ctx.curve_to(-20, -24, -8, -56, 0, -60)
            ctx.curve_to(8, -56, 20, -24, 22, 4)
            ctx.close_path()
            fill_ink(ctx, self.EAR_INNER, lw=2.4, alpha=ye)
            ctx.restore()

        # tiny magical sparkles around glowing yellow ears when blue Doraemon imagines them
        if yb < 0.5 and ye > 0.35:
            _star4(ctx, -162 + turn * 16, -346, 15.0 * ye, hexc("#FFF6A8"), lw=2.0, ink=hexc("#C48A18"), alpha=ye)
            _star4(ctx, 166 + turn * 16, -340, 13.0 * ye, hexc("#FFF6A8"), lw=2.0, ink=hexc("#C48A18"), alpha=ye)

    def draw_head(self, ctx, st):
        # draw ears just behind the round skull contour so they sit cleanly on top of his head!
        self._draw_yellow_ears(ctx, st)
        col = self._body_color(st)
        if col == self.BLUE:
            super().draw_head(ctx, st)
            return
        orig = self.BLUE
        self.BLUE = col
        try:
            super().draw_head(ctx, st)
        finally:
            self.BLUE = orig


# ---------------------------------------------------------------------------
# NOBITA EP 11 (clean subclass of Nobita — adds Ep11 poses + taped yellow paper ears!)
# ---------------------------------------------------------------------------
class NobitaEp11(Nobita):
    name = "nobita_ep11"

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(paper_ears=0.0))
        self.exprs["joy_cry"] = dict(
            self.exprs["laugh"], eyes="happy", mouth="grin", tears=1.0, blush=0.55, sob=0.4
        )
        P = self.poses
        # holding his zero math test sadly out to the side (natural elbow hanging downward!)
        P["hold_zero"] = dict(
            P["stand"],
            arm_r_tgt=None,
            arm_r_sh=34.0,
            arm_r_el=44.0,
            arm_l_tgt=None,
            arm_l_sh=12.0,
            arm_l_el=-10.0,
            hand_r="fist",
            hand_l="open",
            prop_r="zero_test",
            prop_r_rot=8.0,
            prop_l=None,
            prop_mid=None,
            head_tilt=-6.0,
            lean=-2.0,
        )
        # holding open "EAR RESTORE" pill box with both hands at the edges (natural chest height, label 100% clear!)
        P["hold_box"] = dict(
            P["stand"],
            arm_l_tgt=(-78, -352),
            arm_r_tgt=(78, -352),
            hand_l="fist",
            hand_r="fist",
            prop_l=None,
            prop_r=None,
            prop_mid="pill_box",
            head_tilt=9.0,
            lean=2.0,
        )
        # snipping yellow construction paper cat ears with craft scissors
        P["cut_paper"] = dict(
            P["stand"],
            arm_l_tgt=(-76, -354),
            arm_r_tgt=(84, -356),
            hand_l="fist",
            hand_r="fist",
            prop_l=None,
            prop_r=None,
            prop_mid="scissors_paper",
            head_tilt=10.0,
            lean=4.0,
        )
        # cheerful arms up showing off his taped yellow paper ears ("Now we match!")
        P["proud_match"] = dict(
            P["stand"],
            arm_l_tgt=(-154, -558),
            arm_r_tgt=(154, -558),
            hand_l="open",
            hand_r="open",
            prop_l=None,
            prop_r=None,
            prop_mid=None,
            head_tilt=-5.0,
            lean=0.0,
        )
        # wiping tears behind glasses (for rainy park whisper beat)
        P["wipe_tears"] = dict(
            P["stand"],
            arm_r_tgt=(36, -540),
            arm_l_tgt=(-64, -334),
            hand_r="fist",
            hand_l="open",
            prop_l=None,
            prop_r=None,
            prop_mid=None,
            head_tilt=-8.0,
            lean=-4.0,
        )

    def _draw_paper_ears(self, ctx, st):
        pe = clamp(st.get("paper_ears", 0.0), 0.0, 1.0)
        if pe <= 0.01:
            return
        turn = clamp(st.get("head_turn", 0.0), -1.0, 1.0)
        paper_y = hexc("#FCE043")
        paper_d = hexc("#E3B71E")
        inner_pk = hexc("#F89DA4")
        tape_col = hexc("#FAF4E2")
        tape_edge = hexc("#D8CEB4")

        # Left & right clumsy hand-cut yellow construction-paper cat ears!
        # Nobita's hair cap top is at y=-198, curved width +-96 at y=-70, +-60 at y=-198.
        ear_specs = [
            # (side, bx, by, rot_deg, w_half, h, tip_dx, flop)
            (-1, -55.0 + turn * 10.0, -178.0, -24.0, 32.0, 74.0, -5.0, False),
            (1, 53.0 + turn * 10.0, -176.0, 18.0, 30.0, 66.0, 7.0, True),
        ]
        for side, bx, by, rot_deg, wh, h, tip_dx, flop in ear_specs:
            ctx.save()
            ctx.translate(bx, by)
            ctx.rotate(math.radians(rot_deg))
            sc = 0.2 + 0.8 * pe
            ctx.scale(sc, sc)

            # slightly wobbly hand-cut construction-paper triangle
            ctx.move_to(-wh, 6)
            ctx.line_to(-wh * 0.72, -h * 0.42)
            ctx.line_to(tip_dx, -h)
            ctx.line_to(wh * 0.78, -h * 0.36)
            ctx.line_to(wh, 4)
            ctx.line_to(4, 8)
            ctx.close_path()
            fill_ink(ctx, paper_y, lw=3.0, alpha=pe)

            # subtle folded-paper crease or scissor snip imperfection
            if flop:
                # cute little bent tip crease on right ear!
                line(ctx, -10, -h * 0.62, 16, -h * 0.54, lw=2.0, col=paper_d, alpha=0.85 * pe)
            else:
                line(ctx, -4, -h * 0.88, -1, 4, lw=1.8, col=paper_d, alpha=0.6 * pe)

            # clumsy hand-drawn pink crayon inner triangle
            ctx.move_to(-wh * 0.46, -2)
            ctx.line_to(tip_dx * 0.65, -h * 0.62)
            ctx.line_to(wh * 0.42, -3)
            ctx.close_path()
            fill_ink(ctx, inner_pk, lw=2.0, alpha=0.92 * pe)

            # crooked WHITE MASKING TAPE strips securing the paper ear onto Nobita's hair!
            if side < 0:
                # main diagonal tape strip across base
                ctx.save()
                ctx.translate(-2, 12)
                ctx.rotate(math.radians(14))
                ctx.move_to(-32, -8)
                ctx.line_to(30, -9)
                ctx.line_to(33, -2)
                ctx.line_to(28, 3)
                ctx.line_to(32, 9)
                ctx.line_to(-30, 10)
                ctx.line_to(-34, 3)
                ctx.line_to(-29, -3)
                ctx.close_path()
                fill_ink(ctx, tape_col, lw=2.2, alpha=0.96 * pe)
                line(ctx, -24, 0, 22, -1, lw=1.4, col=tape_edge, alpha=0.7 * pe)
                ctx.restore()
                # cute tiny second criss-cross piece of tape!
                ctx.save()
                ctx.translate(14, 15)
                ctx.rotate(math.radians(-32))
                ctx.rectangle(-16, -6, 32, 12)
                fill_ink(ctx, tape_col, lw=2.0, alpha=0.94 * pe)
                ctx.restore()
            else:
                # crooked slightly wider masking tape strip on right ear
                ctx.save()
                ctx.translate(2, 11)
                ctx.rotate(math.radians(-12))
                ctx.move_to(-34, -9)
                ctx.line_to(32, -8)
                ctx.line_to(35, -1)
                ctx.line_to(30, 4)
                ctx.line_to(34, 10)
                ctx.line_to(-32, 9)
                ctx.line_to(-35, 2)
                ctx.line_to(-30, -3)
                ctx.close_path()
                fill_ink(ctx, tape_col, lw=2.2, alpha=0.96 * pe)
                line(ctx, -24, 1, 24, 0, lw=1.4, col=tape_edge, alpha=0.7 * pe)
                ctx.restore()
            ctx.restore()

    def draw_head(self, ctx, st):
        super().draw_head(ctx, st)
        # Drawn inside head coordinate frame -> automatically honors head_tilt, head_dy, lean, sit, lie!
        self._draw_paper_ears(ctx, st)


# ---------------------------------------------------------------------------
# BULLY KID (Gian/Suneo-inspired neighborhood schoolkid for rain teasing beat)
# ---------------------------------------------------------------------------
class BullyKid(Biped):
    name = "bully_kid"
    SKIN = hexc("#F4CB9E")
    HAIR = hexc("#2B2220")
    SHIRT = hexc("#F07828")        # vibrant Gian-style burnt orange
    STRIPE = hexc("#298F9E")       # bold teal chest band
    SHORTS = hexc("#4A423C")
    SOCK = (1.0, 1.0, 1.0)
    SHOE = hexc("#D85538")
    hip_y = -258.0
    sit_drop = 170.0
    shoulder = (74.0, -474.0)
    l_upper, l_fore = 90.0, 84.0
    arm_w = 38.0
    arm_col = SHIRT
    neck = (0.0, -496.0)
    hand_r_px = 20.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=16.0, arm_l_el=-10.0, arm_r_sh=16.0, arm_r_el=-10.0,
            hand_l="open", hand_r="open", variant="orange",
        ))
        self.exprs["mock_laugh"] = dict(
            self.exprs["laugh"], eyes="happy", mouth="grin", brow=-0.65, blush=0.22
        )
        self.exprs["smirk"] = dict(
            self.exprs["smile"], eyes="open", mouth="grin", brow=-0.55, lid=0.18
        )
        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0,
            arm_l_sh=16.0, arm_l_el=-10.0, arm_r_sh=16.0, arm_r_el=-10.0,
            arm_l_tgt=None, arm_r_tgt=None,
            prop_l=None, prop_r=None, prop_mid=None,
            arm_l_back=False, arm_r_back=False,
            hand_l="open", hand_r="open",
            head_tilt=0.0, head_dy=0.0, legs_hidden=False,
        )
        # pointing mockingly straight across with left arm while clutching belly laughing with right hand
        P["point_laugh"] = dict(
            P["stand"],
            arm_l_tgt=None,
            arm_l_sh=80.0,
            arm_l_el=14.0,
            arm_r_tgt=(56, -342),
            hand_l="point",
            hand_r="fist",
            lean=-6.0,
            head_tilt=8.0,
        )
        # waving Nobita's red '0' test paper high in right hand while pointing straight across with left hand!
        P["wave_test"] = dict(
            P["stand"],
            arm_r_tgt=(178, -565),
            arm_l_tgt=None,
            arm_l_sh=78.0,
            arm_l_el=16.0,
            hand_r="fist",
            hand_l="point",
            prop_r="zero_test",
            prop_r_rot=12.0,
            lean=-5.0,
            head_tilt=5.0,
        )

    def _shirt_cols(self, st: Dict[str, Any]):
        if st.get("variant") == "teal":
            return self.STRIPE, self.SHIRT
        return self.SHIRT, self.STRIPE

    def draw_local(self, ctx, st):
        self._cur_arm_col = self._shirt_cols(st)[0]
        super().draw_local(ctx, st)

    def draw_arm_tube(self, ctx, S, E, W):
        # short-sleeve tee: shirt sleeve on upper half, bare skin forearm on lower half!
        mid = (S[0] + (E[0] - S[0]) * 0.65, S[1] + (E[1] - S[1]) * 0.65)
        tube(ctx, [mid, E, W], self.arm_w * 0.78, self.SKIN)
        tube(ctx, [S, mid], self.arm_w, getattr(self, "_cur_arm_col", self.SHIRT))

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 36, -250 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 112, hip[1] + d1[1] * 112)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 116, knee[1] + d2[1] * 116)
            tube(ctx, [hip, knee, ankle], 30, self.SKIN)
            sock_top = (knee[0] + d2[0] * 56, knee[1] + d2[1] * 56)
            tube(ctx, [sock_top, ankle], 33, self.SOCK)
            ellipse(ctx, ankle[0] + side * 10, ankle[1] + 4, 46, 19)
            fill_ink(ctx, self.SHOE)
            line(ctx, ankle[0] - 14 + side * 10, ankle[1] - 4, ankle[0] + 22 + side * 10, ankle[1] - 4,
                 lw=2.6, col=(1, 1, 1))

    def draw_torso(self, ctx, st):
        shirt, stripe = self._shirt_cols(st)
        # sturdy shorts
        ctx.move_to(-76, -312)
        ctx.line_to(76, -312)
        ctx.line_to(84, -234)
        ctx.line_to(8, -234)
        ctx.line_to(0, -256)
        ctx.line_to(-8, -234)
        ctx.line_to(-84, -234)
        ctx.close_path()
        fill_ink(ctx, self.SHORTS)
        # chunky neck
        ctx.rectangle(-20, -508, 40, 32)
        fill_ink(ctx, self.SKIN)
        # broad boxy bully tee
        ctx.move_to(-64, -486)
        ctx.curve_to(-84, -480, -90, -460, -86, -424)
        ctx.line_to(-80, -304)
        ctx.curve_to(-34, -296, 34, -296, 80, -304)
        ctx.line_to(86, -424)
        ctx.curve_to(90, -460, 84, -480, 64, -486)
        ctx.close_path()
        fill_ink(ctx, shirt)
        # signature bold horizontal chest stripe
        ctx.move_to(-84, -412)
        ctx.curve_to(-34, -404, 34, -404, 84, -412)
        ctx.line_to(82, -372)
        ctx.curve_to(34, -364, -34, -364, -82, -372)
        ctx.close_path()
        fill_ink(ctx, stripe, lw=3.0)
        # crew-neck collar ring
        ctx.move_to(-28, -484)
        ctx.curve_to(-12, -466, 12, -466, 28, -484)
        stroke(ctx, lw=4.2, col=INK)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 22.0
        # ears
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 96 + turn * 8, -90, 18, 22)
            fill_ink(ctx, self.SKIN)
        # wide chunky round-jawed Gian-like head
        ctx.move_to(-94 + turn * 6, -104)
        ctx.curve_to(-98, -172, -58, -196, turn * 6, -196)
        ctx.curve_to(58, -196, 98, -172, 94 + turn * 6, -104)
        ctx.curve_to(102, -38, 66, 2, turn * 6, 4)
        ctx.curve_to(-66, 2, -102, -38, -94 + turn * 6, -104)
        ctx.close_path()
        fill_ink(ctx, self.SKIN)

        # iconic jagged buzz-cut hair cap with M-shaped forehead hairline
        ctx.move_to(-96 + turn * 4, -86)
        ctx.curve_to(-106, -158, -68, -204, turn * 6, -204)
        ctx.curve_to(68, -204, 106, -158, 96 + turn * 4, -86)
        ctx.line_to(84 + turn * 4, -124)
        ctx.line_to(56 + fx * 0.7, -154)
        ctx.line_to(24 + fx * 0.8, -142)
        ctx.line_to(0 + fx, -158)
        ctx.line_to(-24 + fx * 0.8, -142)
        ctx.line_to(-56 + fx * 0.7, -154)
        ctx.line_to(-84 + turn * 4, -124)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)

        # bold thick mischievous eyebrows
        br = st["brow"]
        for side in (-1, 1):
            bx = fx + side * 38
            ix, iy = bx - side * 18, -128 - 10 * br
            ox, oy = bx + side * 18, -128 + 8 * br
            line(ctx, ix, iy, ox, oy, lw=6.0, col=self.HAIR)

        # eyes
        eo, shape = st["eye_open"], st["eyes"]
        for side in (-1, 1):
            cx, cy = fx + side * 38, -100
            if shape == "happy":
                ctx.move_to(cx - 18, cy + 8)
                ctx.curve_to(cx - 6, cy - 12, cx + 6, cy - 12, cx + 18, cy + 8)
                stroke(ctx, lw=4.8)
            elif shape in ("sad_closed", "sleep"):
                ctx.move_to(cx - 16, cy - 2)
                ctx.curve_to(cx - 6, cy + 10, cx + 6, cy + 10, cx + 16, cy - 2)
                stroke(ctx, lw=4.4)
            elif eo < 0.2:
                line(ctx, cx - 15, cy + 2, cx + 15, cy + 2, lw=4.0)
            else:
                ellipse(ctx, cx, cy, 18, 20 * eo)
                fill_ink(ctx, (1, 1, 1), lw=3.2)
                px = cx + st["pupil_x"] * 8 - side * 2
                py = cy + 2 + st["pupil_y"] * 7
                ellipse(ctx, px, py, 6.5 * st["pupil_s"], 7.8 * st["pupil_s"])
                fill_only(ctx, INK)

        # round bully button nose
        ellipse(ctx, fx * 1.15, -72, 11, 9)
        fill_ink(ctx, mix(self.SKIN, hexc("#D98E66"), 0.35), lw=2.6)

        # big loud expressive mouth
        self._mouth(ctx, st, fx * 1.1)
        blush(ctx, fx - 62, -60, 15, 7, st["blush"])
        blush(ctx, fx + 62, -60, 15, 7, st["blush"])
        sweat_drop(ctx, 102, -152, 12, st["sweat"])

    def _mouth(self, ctx, st, mx):
        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "smile_closed"):
            m = "talk"
        red, tongue = hexc("#D43D37"), hexc("#F2887C")
        y = -36
        if m in ("grin", "smile"):
            w = 48 if m == "grin" else 34
            h = 34 if m == "grin" else 22
            ctx.move_to(mx - w, y - 8)
            ctx.curve_to(mx - 14, y - 2, mx + 14, y - 2, mx + w, y - 8)
            ctx.curve_to(mx + w * 0.85, y + h, mx - w * 0.85, y + h, mx - w, y - 8)
            ctx.close_path()
            fill_ink(ctx, red, lw=3.2)
            # bright cartoon teeth row at top of mocking laugh!
            ctx.save()
            ctx.move_to(mx - w, y - 8)
            ctx.curve_to(mx - 14, y - 2, mx + 14, y - 2, mx + w, y - 8)
            ctx.curve_to(mx + w * 0.85, y + h, mx - w * 0.85, y + h, mx - w, y - 8)
            ctx.clip()
            ctx.rectangle(mx - w, y - 10, w * 2, 13)
            fill_ink(ctx, (1, 1, 1), lw=2.2)
            ellipse(ctx, mx, y + h * 0.65, w * 0.45, 9)
            fill_only(ctx, tongue)
            ctx.restore()
        elif m == "smile_closed":
            ctx.move_to(mx - 26, y - 4)
            ctx.curve_to(mx - 8, y + 10, mx + 8, y + 10, mx + 26, y - 4)
            stroke(ctx, lw=3.6)
        elif m == "talk":
            ellipse(ctx, mx, y + 2, 18, 4 + 14 * talk)
            fill_ink(ctx, red, lw=3.0)
        elif m == "o":
            ellipse(ctx, mx, y + 2, 13, 16)
            fill_ink(ctx, red, lw=3.0)
        else:
            line(ctx, mx - 20, y, mx + 20, y, lw=3.4)

    def draw_hand(self, ctx, shape, side, st):
        skin = self.SKIN
        r = self.hand_r_px
        if shape == "point":
            # pointing index finger extended straight along forearm direction (+y in hand local frame!)
            ctx.save()
            ctx.move_to(0, 14)
            ctx.line_to(0, 48)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            stroke(ctx, lw=13 + 2 * LW, col=INK)
            ctx.move_to(0, 14)
            ctx.line_to(0, 48)
            stroke(ctx, lw=13, col=skin)
            ctx.restore()
            # curled palm + thumb knuckle
            ellipse(ctx, 0, 12, r * 0.95, r * 0.9)
            fill_ink(ctx, skin)
            ellipse(ctx, side * 12, 6, 8, 10, rot=-side * 0.5)
            fill_ink(ctx, skin, lw=2.8)
            return
        if shape == "fist":
            ellipse(ctx, 0, 12, r, r * 0.95)
            fill_ink(ctx, skin)
            line(ctx, -9, 16, 9, 16, lw=2.4)
            return
        ellipse(ctx, side * 13, 8, 8, 11, rot=-side * 0.6)
        fill_ink(ctx, skin, lw=3.0)
        ellipse(ctx, 0, 16, r * 0.95, r * 1.15)
        fill_ink(ctx, skin)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


DORA_EXTRA_CAST = {
    "doraemon_ep11": DoraemonEp11,
    "nobita_ep11": NobitaEp11,
    "bully_kid": BullyKid,
}
