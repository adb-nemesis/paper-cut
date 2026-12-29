#!/usr/bin/env python3
"""
engine/cast/pokemon.py — Procedural on-model Pokémon Episode 010 cast + props.

Characters (all Biped subclasses honouring full shared expression params):
  * Ash          — Iconic Kanto outfit (red/white cap w/ green emblem, spiky black hair,
                   cheek Z-marks, blue jacket w/ white collar & yellow trim, fingerless green gloves)
  * Pikachu      — Adorable on-model yellow electric mouse (~340px at s=1.0), mood-reactive
                   black-tipped ears, red electric cheeks (golden spark_glow aura!), brown back
                   stripes, iconic lightning-bolt tail
  * YoungTrainer — Sweet frail boy in cozy striped light-blue hospital pajamas (stand, sit_bed,
                   hold_taped_ball, whisper_soft, plus lie=1.0 in hospital bed)
  * ProfOak      — Kindly silver-haired professor in white lab coat over burgundy polo

Props (auto-registered into toon_cast.PROPS on import):
  * pokeball       — Glossy red/white Pokéball (1.35x scale)
  * pokeball_taped — HERO PROP: cracked Pokéball patched with warm beige cross-bandage tape
  * pokeball_glow  — Hinged open Pokéball emitting luminous red-white energy beam
"""
from __future__ import annotations

import math
from typing import Any, Dict

from toon_cast import CAST, PROPS, Biped
from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, limb_dir,
                      line, mix, smooth_path, stroke, sweat_drop, tear_stream, tube)


# ---------------------------------------------------------------------------
# shared anime human eyes & mouth helpers (honours every expression param!)
# ---------------------------------------------------------------------------
def _draw_anime_eyes(ctx, st: Dict[str, Any], fx: float, *,
                     sep: float = 28.0, cy: float = -96.0, rx: float = 17.0, ry: float = 21.0,
                     iris_col=None, skin_col=None, brow_col=None, brow_lw: float = 4.0,
                     lash_lw: float = 3.6, brow_gap: float = 8.0):
    eo = st.get("eye_open", 1.0)
    shape = st.get("eyes", "open")
    br = st.get("brow", 0.0)
    skin = skin_col if skin_col is not None else hexc("#FAD8B8")
    iris = iris_col if iris_col is not None else hexc("#4A2C1E")
    bcol = brow_col if brow_col is not None else INK
    for side in (-1, 1):
        cx = fx + side * sep
        if shape == "happy":
            ctx.move_to(cx - rx * 0.85, cy + 5)
            ctx.curve_to(cx - rx * 0.3, cy - ry * 0.65, cx + rx * 0.3, cy - ry * 0.65, cx + rx * 0.85, cy + 5)
            stroke(ctx, lw=lash_lw + 0.6)
        elif shape in ("sad_closed", "sleep"):
            ctx.move_to(cx - rx * 0.85, cy - 2)
            ctx.curve_to(cx - rx * 0.3, cy + ry * 0.55, cx + rx * 0.3, cy + ry * 0.55, cx + rx * 0.85, cy - 2)
            stroke(ctx, lw=lash_lw + 0.4)
        elif eo < 0.14:
            line(ctx, cx - rx * 0.8, cy + 4, cx + rx * 0.8, cy + 4, lw=lash_lw)
        else:
            ery = ry * max(0.0, eo)
            ecy = cy + (ry - ery)
            ellipse(ctx, cx, ecy, rx, ery)
            fill_ink(ctx, (1.0, 1.0, 1.0), lw=2.8)
            ps = st.get("pupil_s", 1.0) * (1.0 + 0.22 * st.get("shine", 0.0))
            px = cx + st.get("pupil_x", 0.0) * rx * 0.42 - side * 2.0
            py = ecy + 2.0 + st.get("pupil_y", 0.0) * ery * 0.40
            ctx.save()
            ellipse(ctx, cx, ecy, rx - 1.5, ery - 1.5)
            ctx.clip()
            # warm iris + deep pupil
            ellipse(ctx, px, py, 9.2 * ps, 11.8 * ps)
            fill_only(ctx, iris)
            ellipse(ctx, px, py + 0.8 * ps, 5.4 * ps, 7.2 * ps)
            fill_only(ctx, INK)
            # primary catchlight (always crisp, brighter with shine)
            ellipse(ctx, px - 3.2 * ps, py - 4.5 * ps, 3.0 * ps, 3.6 * ps)
            fill_only(ctx, (1.0, 1.0, 1.0), 0.96)
            if st.get("shine", 0.0) > 0.05:
                ellipse(ctx, px + 3.0 * ps, py + 4.0 * ps, 2.2 * ps, 2.4 * ps)
                fill_only(ctx, (1.0, 1.0, 1.0), min(1.0, st["shine"] * 1.1))
            # eyelid droop (sad: inner up, determined: inner down)
            lid = st.get("lid", 0.0)
            if lid > 0.02:
                iy = ecy - ery + ery * 2.0 * lid * (1.0 - 0.55 * br)
                oy = ecy - ery + ery * 2.0 * lid * (1.0 + 0.55 * br)
                ix, ox = cx - side * (rx + 2), cx + side * (rx + 2)
                ctx.move_to(ix, ecy - ery - 4)
                ctx.line_to(ix, iy)
                ctx.line_to(ox, oy)
                ctx.line_to(ox, ecy - ery - 4)
                ctx.close_path()
                fill_only(ctx, skin)
                line(ctx, ix, iy, ox, oy, lw=3.0)
            ctx.restore()
            # crisp eye outline + upper anime lash accent
            ellipse(ctx, cx, ecy, rx, ery)
            stroke(ctx, lw=2.8)
            ctx.move_to(cx - rx * 0.95, ecy - ery * 0.25)
            ctx.curve_to(cx - rx * 0.4, ecy - ery * 1.08, cx + rx * 0.4, ecy - ery * 1.08, cx + rx * 0.95, ecy - ery * 0.25)
            stroke(ctx, lw=lash_lw)
        # expressive eyebrows (sad brow > 0 raises inner end; angry/determined brow < 0 lowers inner end)
        by = cy - ry - brow_gap
        line(ctx, cx - side * (rx * 0.85), by - 7.5 * br,
             cx + side * (rx * 0.85), by + 6.0 * br, lw=brow_lw, col=bcol)


def _draw_anime_mouth(ctx, st: Dict[str, Any], mx: float, y: float = -42.0, scale: float = 1.0):
    m = st.get("mouth", "neutral")
    talk = st.get("talk", 0.0)
    if talk > 0.05 and m in ("neutral", "smile_closed", "frown", "wavy"):
        m = "talk"
    red, tongue = hexc("#D6433E"), hexc("#F28880")
    s = scale
    if m in ("smile", "grin"):
        w = (27.0 if m == "grin" else 22.0) * s
        h = (22.0 if m == "grin" else 16.0) * s
        ctx.move_to(mx - w, y - 4 * s)
        ctx.curve_to(mx - 8 * s, y, mx + 8 * s, y, mx + w, y - 4 * s)
        ctx.curve_to(mx + w * 0.72, y + h, mx - w * 0.72, y + h, mx - w, y - 4 * s)
        ctx.close_path()
        fill_ink(ctx, red, lw=2.8)
        ellipse(ctx, mx, y + h * 0.56, w * 0.46, h * 0.26)
        fill_only(ctx, tongue)
    elif m == "chomp":
        ellipse(ctx, mx, y + 2 * s, 16 * s, 13 * s)
        fill_ink(ctx, red, lw=2.8)
        ellipse(ctx, mx, y + 6 * s, 9 * s, 5 * s)
        fill_only(ctx, tongue)
    elif m == "smile_closed":
        ctx.move_to(mx - 19 * s, y - 3 * s)
        ctx.curve_to(mx - 6 * s, y + 8 * s, mx + 6 * s, y + 8 * s, mx + 19 * s, y - 3 * s)
        stroke(ctx, lw=3.1)
    elif m == "frown":
        ctx.move_to(mx - 16 * s, y + 6 * s)
        ctx.curve_to(mx - 6 * s, y - 5 * s, mx + 6 * s, y - 5 * s, mx + 16 * s, y + 6 * s)
        stroke(ctx, lw=3.1)
    elif m == "wavy":
        pts = [(mx - 18 * s + i * 4.5 * s, y + (3.2 * s if i % 2 else -3.2 * s)) for i in range(9)]
        smooth_path(ctx, pts)
        stroke(ctx, lw=3.0)
    elif m == "o":
        ellipse(ctx, mx, y + 2 * s, 9.5 * s, 12.0 * s)
        fill_ink(ctx, red, lw=2.8)
    elif m == "cry":
        w = 24.0 * s
        ctx.move_to(mx - w, y - 5 * s)
        ctx.line_to(mx + w, y - 5 * s)
        ctx.curve_to(mx + w * 0.78, y + 22 * s, mx - w * 0.78, y + 22 * s, mx - w, y - 5 * s)
        ctx.close_path()
        fill_ink(ctx, red, lw=2.8)
        ellipse(ctx, mx, y + 11 * s, w * 0.45, 5.5 * s)
        fill_only(ctx, tongue)
    elif m == "talk":
        ellipse(ctx, mx, y + 2 * s, 13 * s, (3.5 + 10.5 * talk) * s)
        fill_ink(ctx, red, lw=2.8)
    else:
        line(ctx, mx - 14 * s, y, mx + 14 * s, y, lw=3.0)


# ---------------------------------------------------------------------------
# HERO PROPS (Pokéball, Cracked Taped Pokéball, Glowing Open Pokéball)
# ---------------------------------------------------------------------------
def draw_pokeball(ctx, s: float = 1.35, rot: float = 0.0, btn_red: float = 0.0):
    """Iconic glossy red-and-white Pokéball with black band and crisp white center button."""
    ctx.save()
    ctx.scale(s, s)
    if rot:
        ctx.rotate(math.radians(rot))
    r = 26.0
    red = hexc("#E6322E")
    red_hi = hexc("#F8766E")
    white = hexc("#FDFDFB")
    white_sh = hexc("#DCE4EC")
    band = hexc("#262024")

    # full sphere clipped interior
    ctx.save()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.clip()
    # white bottom base + subtle cool bottom crescent shade
    ctx.rectangle(-r - 2, -r - 2, 2 * r + 4, 2 * r + 4)
    fill_only(ctx, white)
    ellipse(ctx, 7, 13, 28, 22)
    fill_only(ctx, white_sh, 0.75)
    # red top hemisphere + soft cel highlight
    ctx.rectangle(-r - 2, -r - 2, 2 * r + 4, r + 2)
    fill_only(ctx, red)
    ellipse(ctx, -9, -12, 16, 10, rot=-0.35)
    fill_only(ctx, red_hi, 0.55)
    ellipse(ctx, -10, -14, 6.2, 3.6, rot=-0.42)
    fill_only(ctx, (1.0, 1.0, 1.0), 0.88)
    # bold black equator band
    ctx.rectangle(-r - 2, -4.4, 2 * r + 4, 8.8)
    fill_only(ctx, band)
    ctx.restore()

    # outer crisp warm-ink circle
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    stroke(ctx, lw=2.8, col=INK)

    # center button ring + white (or softly red-lit) press button
    ellipse(ctx, 0, 0, 9.6, 9.6)
    fill_ink(ctx, band, lw=1.8)
    btn_col = mix(hexc("#FFFFFF"), hexc("#FF5048"), clamp(btn_red))
    ellipse(ctx, 0, 0, 6.2, 6.2)
    fill_ink(ctx, btn_col, lw=1.6)
    ellipse(ctx, 0, 0, 3.4, 3.4)
    stroke(ctx, lw=1.3, col=hexc("#C4403A") if btn_red > 0.35 else hexc("#B5C0CC"))
    if btn_red > 0.25:
        g = cairo.RadialGradient(0, 0, 2, 0, 0, 18)
        g.add_color_stop_rgba(0, 1.0, 0.32, 0.25, 0.72 * btn_red)
        g.add_color_stop_rgba(1, 1.0, 0.32, 0.25, 0.0)
        ctx.set_source(g)
        ctx.arc(0, 0, 18, 0, 2 * math.pi)
        ctx.fill()
    ctx.restore()


def draw_pokeball_taped(ctx, s: float = 1.35, rot: float = 0.0, btn_red: float = 0.0):
    """HERO PROP: Iconic Pokéball with tiny crack + warm beige cross-bandage tape strip!"""
    ctx.save()
    ctx.scale(s, s)
    if rot:
        ctx.rotate(math.radians(rot))
    # draw base Pokéball at 1.0 inside our scaled transform
    draw_pokeball(ctx, s=1.0, rot=0.0, btn_red=btn_red)

    # tiny dark hairline crack peeking out from beneath the tape on upper-right red shell
    ctx.move_to(5, -23)
    ctx.line_to(9, -16)
    ctx.line_to(14, -12)
    ctx.line_to(12, -5)
    stroke(ctx, lw=2.0, col=INK)
    line(ctx, 9, -16, 16, -18, lw=1.5, col=INK)

    # warm beige cross-bandage tape strips (classic heartfelt anime X-patch!)
    tape = hexc("#EDD4A4")
    tape_mid = hexc("#DFC086")
    tape_ink = hexc("#5A3E28")
    for ang_deg, cx, cy in ((-32.0, 10.5, -12.5), (42.0, 10.5, -12.5)):
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(math.radians(ang_deg))
        # rounded bandage strip
        w, h = 11.5, 4.4
        ctx.move_to(-w + 2.2, -h)
        ctx.line_to(w - 2.2, -h)
        ctx.curve_to(w, -h, w, h, w - 2.2, h)
        ctx.line_to(-w + 2.2, h)
        ctx.curve_to(-w, h, -w, -h, -w + 2.2, -h)
        ctx.close_path()
        fill_ink(ctx, tape, lw=1.7, ink=tape_ink)
        # center gauze pad + subtle bandage perforations
        ctx.rectangle(-3.4, -h + 0.9, 6.8, 2 * h - 1.8)
        fill_only(ctx, tape_mid, 0.75)
        for px in (-7.2, -5.2, 5.2, 7.2):
            ellipse(ctx, px, 0, 0.75, 0.75)
            fill_only(ctx, tape_ink, 0.55)
        ctx.restore()
    ctx.restore()


def draw_pokeball_glow(ctx, s: float = 1.35, rot: float = 0.0, glow: float = 1.0):
    """Hinged-open Pokéball radiating a luminous red-white capture/release energy beam!"""
    ctx.save()
    ctx.scale(s, s)
    if rot:
        ctx.rotate(math.radians(rot))
    r = 25.0
    red = hexc("#E6322E")
    white = hexc("#FDFDFB")
    band = hexc("#262024")

    # outer soft crimson-gold energy halo
    g = cairo.RadialGradient(0, -6, 6, 0, -6, 64)
    g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.88, 0.92 * glow)
    g.add_color_stop_rgba(0.38, 1.0, 0.34, 0.30, 0.68 * glow)
    g.add_color_stop_rgba(1.0, 1.0, 0.25, 0.22, 0.0)
    ctx.set_source(g)
    ctx.arc(0, -6, 64, 0, 2 * math.pi)
    ctx.fill()

    # upward/forward energy beam cone emerging from the opened mouth
    ctx.save()
    ctx.move_to(-12, -2)
    ctx.line_to(-46, -82)
    ctx.line_to(46, -82)
    ctx.line_to(12, -2)
    ctx.close_path()
    bg = cairo.LinearGradient(0, -2, 0, -82)
    bg.add_color_stop_rgba(0.0, 1.0, 0.96, 0.92, 0.92 * glow)
    bg.add_color_stop_rgba(0.45, 1.0, 0.36, 0.32, 0.65 * glow)
    bg.add_color_stop_rgba(1.0, 1.0, 0.30, 0.26, 0.0)
    ctx.set_source(bg)
    ctx.fill()
    ctx.restore()

    # bottom white hemisphere (seated)
    ctx.save()
    ctx.move_to(-r, 3)
    ctx.arc(0, 3, r, 0, math.pi)
    ctx.close_path()
    fill_ink(ctx, white, lw=2.6)
    ctx.rectangle(-r, 1, 2 * r, 5.5)
    fill_ink(ctx, band, lw=1.6)
    ctx.restore()

    # hinged top red dome tilted open!
    ctx.save()
    ctx.translate(-r + 2, -2)
    ctx.rotate(math.radians(-30))
    ctx.translate(r - 2, 2)
    ctx.move_to(-r, -2)
    ctx.arc(0, -2, r, math.pi, 2 * math.pi)
    ctx.close_path()
    fill_ink(ctx, red, lw=2.6)
    ellipse(ctx, -9, -14, 6.0, 3.4, rot=-0.4)
    fill_only(ctx, (1.0, 1.0, 1.0), 0.82)
    ctx.rectangle(-r, -6, 2 * r, 5.2)
    fill_ink(ctx, band, lw=1.6)
    ctx.restore()

    # bright white-hot energy core inside the open mouth + glowing button
    ellipse(ctx, 2, -2, 16, 8)
    fill_only(ctx, (1.0, 0.97, 0.94), 0.95 * glow)
    ellipse(ctx, 0, 5, 8.2, 8.2)
    fill_ink(ctx, band, lw=1.6)
    ellipse(ctx, 0, 5, 5.0, 5.0)
    fill_ink(ctx, hexc("#FF5E52"), lw=1.4)

    # crisp floating spark stars
    for sx, sy, sr in ((-20, -44, 4.2), (18, -56, 3.6), (2, -32, 3.0)):
        ellipse(ctx, sx, sy, sr, sr)
        fill_only(ctx, (1.0, 0.98, 0.90), 0.9 * glow)
    ctx.restore()


POKE_PROPS = {
    "pokeball": lambda ctx: draw_pokeball(ctx, 1.35),
    "pokeball_taped": lambda ctx: draw_pokeball_taped(ctx, 1.35),
    "pokeball_glow": lambda ctx: draw_pokeball_glow(ctx, 1.35),
}


# ---------------------------------------------------------------------------
# 1. ASH (Iconic Kanto Trainer!)
# ---------------------------------------------------------------------------
class Ash(Biped):
    name = "ash"
    SKIN = hexc("#FAD8B8")
    SKIN_D = hexc("#E4B792")
    HAIR = hexc("#1E202B")
    CAP_RED = hexc("#E52B2B")
    CAP_RED_D = hexc("#B81E22")
    CAP_WHITE = hexc("#FAF9F4")
    CAP_GREEN = hexc("#28A84B")
    JACKET = hexc("#2B6EDB")
    JACKET_D = hexc("#1F54B0")
    TRIM_YEL = hexc("#F6CA2E")
    UNDERSHIRT = hexc("#282B36")
    GLOVE = hexc("#2BA652")
    GLOVE_CUFF = hexc("#A8E0B4")
    JEANS = hexc("#4A6EA6")
    SHOE_RED = hexc("#DE3232")
    WHITE = hexc("#FAF9F5")

    hip_y = -238.0
    sit_drop = 152.0
    shoulder = (58.0, -424.0)
    l_upper, l_fore = 78.0, 74.0
    arm_w = 29.0
    arm_col = JACKET
    neck = (0.0, -444.0)
    hand_r_px = 17.5

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=12.0, arm_l_el=-8.0, arm_r_sh=12.0, arm_r_el=-8.0,
            hand_l="open", hand_r="open", mud=0.0,
        ))
        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0, arm_l_sh=12, arm_l_el=-8, arm_r_sh=12, arm_r_el=-8,
            arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
            arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
            head_tilt=0, head_dy=0, legs_hidden=False, mud=0.0,
        )
        P["hold_ball"] = dict(
            P["stand"], lean=4,
            arm_l_sh=16, arm_l_el=-14, hand_l="fist",
            arm_r_sh=46, arm_r_el=48, hand_r="open",
            prop_r="pokeball", prop_r_rot=0, head_tilt=-3,
        )
        P["hold_taped_ball"] = dict(P["hold_ball"], prop_r="pokeball_taped")
        P["kneel_storm"] = dict(
            P["stand"], sit=1.0, lean=10, mud=1.0,
            arm_l_sh=20, arm_l_el=-28, hand_l="open",
            arm_r_sh=40, arm_r_el=56, hand_r="open",
            prop_r="pokeball_taped", prop_r_rot=-6, head_tilt=8, head_dy=6,
        )
        P["hug_pika"] = dict(
            P["stand"], sit=0.0, lean=4,
            arm_l_sh=32, arm_l_el=-84, hand_l="open",
            arm_r_sh=32, arm_r_el=-84, hand_r="open",
            head_tilt=6, head_dy=4,
        )
        P["smile_shoulder"] = dict(
            P["stand"], lean=-2,
            arm_l_sh=34, arm_l_el=-58, hand_l="fist",
            arm_r_sh=118, arm_r_el=24, hand_r="fist",
            head_tilt=-5,
        )
        P["sit"] = dict(P["stand"], sit=1.0)

    def draw_arm_tube(self, ctx, S, E, W):
        # Kanto Ash wears a short-sleeve blue jacket with yellow cuff over skin forearm!
        dx, dy = E[0] - S[0], E[1] - S[1]
        sleeve_end = (S[0] + dx * 0.72, S[1] + dy * 0.72)
        # full skin arm underneath so elbow joins cleanly
        tube(ctx, [S, E, W], self.arm_w - 5.0, self.SKIN)
        # blue jacket short sleeve over upper arm
        tube(ctx, [S, sleeve_end], self.arm_w + 3.0, self.JACKET)
        # yellow cuff stripe right at sleeve end
        ang = math.atan2(dy, dx)
        nx, ny = -math.sin(ang) * (self.arm_w * 0.56), math.cos(ang) * (self.arm_w * 0.56)
        line(ctx, sleeve_end[0] - nx, sleeve_end[1] - ny,
             sleeve_end[0] + nx, sleeve_end[1] + ny, lw=5.5, col=self.TRIM_YEL)

    def draw_hand(self, ctx, shape, side, st):
        # Iconic green fingerless gloves with skin fingers!
        r = self.hand_r_px
        # glove cuff at wrist
        ctx.rectangle(-12, -2, 24, 9)
        fill_ink(ctx, self.GLOVE_CUFF, lw=2.2)
        if shape == "fist":
            ellipse(ctx, 0, 14, r * 1.0, r * 0.95)
            fill_ink(ctx, self.GLOVE, lw=3.0)
            # curled skin knuckles peeking out
            ellipse(ctx, 0, 21, r * 0.65, 5.5)
            fill_ink(ctx, self.SKIN, lw=2.2)
            line(ctx, -7, 17, 7, 17, lw=2.0)
            return
        # fingerless glove palm + skin fingers & thumb
        ellipse(ctx, side * 12, 10, 6.5, 10.5, rot=-side * 0.55)
        fill_ink(ctx, self.SKIN, lw=2.6)
        ellipse(ctx, 0, 22, r * 0.85, r * 0.75)
        fill_ink(ctx, self.SKIN, lw=2.8)
        for k in (-6, 0, 6):
            line(ctx, k, 25, k, 32, lw=1.9)
        # green fingerless glove body over palm/back of hand
        ellipse(ctx, 0, 13, r * 0.95, r * 0.82)
        fill_ink(ctx, self.GLOVE, lw=2.8)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        mud = st.get("mud", 0.0)
        if st["sit"] > 0.5:
            # Kneeling firmly on knees in the mud (hips sit at y = -238 + 152 = -86)
            for side in (-1, 1):
                # tucked rear sneaker peeking cleanly behind bent calf
                ellipse(ctx, side * 66, -15 + bob, 26, 13, rot=side * 0.12)
                fill_ink(ctx, self.SHOE_RED)
                ellipse(ctx, side * 74, -13 + bob, 11, 7)
                fill_only(ctx, self.WHITE)
                # bent kneeling thighs from hip down squarely onto planted knees
                hip = (side * 24, -84 + bob)
                knee = (side * 34, -18 + bob)
                tube(ctx, [hip, knee], 34, self.JEANS)
                # rounded kneecap crease + mud smear
                ellipse(ctx, knee[0], knee[1] + 2, 19, 13)
                fill_ink(ctx, self.JEANS, lw=3.0)
                if mud > 0.3:
                    ellipse(ctx, knee[0], knee[1] + 3, 15, 7)
                    fill_only(ctx, hexc("#5E4532"), 0.72 * mud)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 28, -234 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 102, hip[1] + d1[1] * 102)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 106, knee[1] + d2[1] * 106)
            tube(ctx, [hip, knee, ankle], 28, self.JEANS)
            # cuffed jeans hem
            line(ctx, ankle[0] - 13, ankle[1] - 4, ankle[0] + 13, ankle[1] - 4, lw=5.0, col=hexc("#7E9EC9"))
            # iconic red-and-white sneakers
            sx, sy = ankle[0] + side * 10, ankle[1] + 5
            ellipse(ctx, sx, sy, 40, 17)
            fill_ink(ctx, self.SHOE_RED)
            # white sneaker sole + toe cap
            ctx.move_to(sx - 36, sy + 7)
            ctx.curve_to(sx - 10, sy + 18, sx + 10, sy + 18, sx + 36, sy + 7)
            stroke(ctx, lw=5.0, col=self.WHITE)
            ellipse(ctx, sx + side * 24, sy + 1, 14, 10)
            fill_ink(ctx, self.WHITE, lw=2.2)
            line(ctx, sx - 6, sy - 6, sx + 10, sy - 6, lw=2.6, col=self.TRIM_YEL)

    def draw_torso(self, ctx, st):
        # solid neck extending up into head so zero floating neck!
        ctx.rectangle(-16, -464, 32, 42)
        fill_ink(ctx, self.SKIN)
        # hips / jeans waistband
        ctx.move_to(-56, -278)
        ctx.line_to(56, -278)
        ctx.line_to(62, -220)
        ctx.line_to(8, -220)
        ctx.line_to(0, -236)
        ctx.line_to(-8, -220)
        ctx.line_to(-62, -220)
        ctx.close_path()
        fill_ink(ctx, self.JEANS)
        # dark undershirt center
        ctx.move_to(-50, -440)
        ctx.line_to(50, -440)
        ctx.line_to(56, -274)
        ctx.line_to(-56, -274)
        ctx.close_path()
        fill_ink(ctx, self.UNDERSHIRT)
        # blue jacket left & right panels
        for side in (-1, 1):
            ctx.move_to(side * 16, -440)
            ctx.line_to(side * 54, -440)
            ctx.curve_to(side * 68, -434, side * 70, -412, side * 66, -370)
            ctx.line_to(side * 62, -274)
            ctx.line_to(side * 14, -274)
            ctx.close_path()
            fill_ink(ctx, self.JACKET)
            # white chest pocket flap + yellow trim line along bottom hem
            ctx.rectangle(side * 24 if side > 0 else -50, -374, 26, 20)
            fill_ink(ctx, self.WHITE, lw=2.2)
            line(ctx, side * 16, -280, side * 60, -280, lw=5.5, col=self.TRIM_YEL)
            # crisp white upturned jacket collar
            ctx.move_to(side * 14, -424)
            ctx.line_to(side * 34, -456)
            ctx.line_to(side * 46, -432)
            ctx.line_to(side * 20, -410)
            ctx.close_path()
            fill_ink(ctx, self.WHITE, lw=2.8)
        # optional mud scuff on jacket in storm
        mud = st.get("mud", 0.0)
        if mud > 0.3:
            ellipse(ctx, -34, -315, 16, 9, rot=-0.2)
            fill_only(ctx, hexc("#5E4532"), 0.55 * mud)
            ellipse(ctx, 38, -296, 12, 7, rot=0.3)
            fill_only(ctx, hexc("#5E4532"), 0.50 * mud)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 20.0
        # back spiky black hair tufts peeking out cleanly on BOTH sides below the cap!
        for side in (-1, 1):
            bx = side * 68 + turn * 6
            ctx.move_to(bx - side * 16, -124)
            ctx.line_to(bx + side * 36, -112)
            ctx.line_to(bx + side * 14, -92)
            ctx.line_to(bx + side * 40, -76)
            ctx.line_to(bx + side * 10, -64)
            ctx.line_to(bx + side * 24, -46)
            ctx.line_to(bx - side * 14, -52)
            ctx.close_path()
            fill_ink(ctx, self.HAIR, lw=3.0)
        # ears
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 74 + turn * 6, -84, 14, 19)
            fill_ink(ctx, self.SKIN)
        # lively anime head silhouette
        ellipse(ctx, turn * 4, -92, 74, 82)
        fill_ink(ctx, self.SKIN)
        # spiky black hair bangs peeking under cap front brim
        ctx.move_to(-66 + turn * 4, -124)
        ctx.line_to(-46 + fx * 0.5, -104)
        ctx.line_to(-28 + fx * 0.7, -126)
        ctx.line_to(-6 + fx * 0.9, -102)
        ctx.line_to(14 + fx * 0.9, -126)
        ctx.line_to(36 + fx * 0.7, -104)
        ctx.line_to(66 + turn * 4, -124)
        ctx.line_to(68 + turn * 4, -148)
        ctx.line_to(-68 + turn * 4, -148)
        ctx.close_path()
        fill_ink(ctx, self.HAIR, lw=2.8)
        # iconic Ash Ketchum eyes, brows, nose, mouth
        _draw_anime_eyes(ctx, st, fx, sep=28.0, cy=-88.0, rx=16.5, ry=20.0,
                         iris_col=hexc("#4D2B1B"), skin_col=self.SKIN, brow_col=self.HAIR,
                         brow_lw=4.2, lash_lw=3.8, brow_gap=6.5)
        # cute anime nose
        nx = fx * 1.15
        ctx.move_to(nx - 2, -74)
        ctx.line_to(nx + 5, -66)
        ctx.line_to(nx - 1, -63)
        stroke(ctx, lw=2.6)
        _draw_anime_mouth(ctx, st, fx * 1.1, y=-42.0, scale=1.0)
        # ICONIC ASH CHEEK Z-MARKS (unmistakable!)
        for side in (-1, 1):
            zx = fx + side * 44
            zy = -66
            ctx.move_to(zx - side * 9, zy - 4)
            ctx.line_to(zx + side * 7, zy - 4)
            ctx.line_to(zx - side * 5, zy + 4)
            ctx.line_to(zx + side * 9, zy + 4)
            stroke(ctx, lw=2.5, col=INK)
        # optional storm mud smudge on cheek
        mud = st.get("mud", 0.0)
        if mud > 0.3:
            ellipse(ctx, fx - 40, -52, 12, 5.5, rot=-0.2)
            fill_only(ctx, hexc("#6B4B34"), 0.65 * mud)
        blush(ctx, fx - 46, -58, 13, 6.5, st["blush"])
        blush(ctx, fx + 46, -58, 13, 6.5, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 28, -70, -70 + 135 * st["tears"], 13, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.5))
        sweat_drop(ctx, 84, -142, 11, st["sweat"])

        # ICONIC RED-AND-WHITE KANTO CAP (with green Pokémon League triangle emblem!)
        cx = turn * 4
        # red dome crown
        ctx.move_to(cx - 76, -126)
        ctx.curve_to(cx - 82, -196, cx - 34, -214, cx, -214)
        ctx.curve_to(cx + 34, -214, cx + 82, -196, cx + 76, -126)
        ctx.close_path()
        fill_ink(ctx, self.CAP_RED, lw=3.4)
        # crisp white front cap panel
        ctx.move_to(cx - 46 + fx * 0.5, -130)
        ctx.curve_to(cx - 48 + fx * 0.5, -186, cx - 20 + fx * 0.5, -206, cx + fx * 0.6, -206)
        ctx.curve_to(cx + 20 + fx * 0.5, -206, cx + 48 + fx * 0.5, -186, cx + 46 + fx * 0.5, -130)
        ctx.close_path()
        fill_ink(ctx, self.CAP_WHITE, lw=2.8)
        # iconic GREEN Pokémon League triangle/L emblem on white panel!
        ex = cx + fx * 0.65
        ctx.move_to(ex - 20, -148)
        ctx.line_to(ex, -184)
        ctx.line_to(ex + 22, -148)
        ctx.line_to(ex + 10, -148)
        ctx.line_to(ex, -166)
        ctx.line_to(ex - 8, -155)
        ctx.line_to(ex + 6, -155)
        ctx.line_to(ex + 11, -148)
        ctx.close_path()
        fill_ink(ctx, self.CAP_GREEN, lw=2.0)
        # red curved cap visor brim (classic forward-arching baseball bill!)
        ctx.move_to(cx - 80, -126)
        ctx.curve_to(cx - 38, -146, cx + 38, -146, cx + 80, -126)
        ctx.curve_to(cx + 88, -112, cx + 42, -108, cx + fx * 0.4, -108)
        ctx.curve_to(cx - 42, -108, cx - 88, -112, cx - 80, -126)
        ctx.close_path()
        fill_ink(ctx, self.CAP_RED, lw=3.2)
        # crisp underside visor shade line
        ctx.move_to(cx - 66, -116)
        ctx.curve_to(cx, -124, cx, -124, cx + 66, -116)
        stroke(ctx, lw=2.4, col=self.CAP_RED_D)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# 2. PIKACHU (Adorable On-Model Electric Mouse — ~340px tall at s=1.0!)
# ---------------------------------------------------------------------------
class Pikachu(Biped):
    name = "pikachu"
    YELLOW = hexc("#F8D030")
    YELLOW_HI = hexc("#FFF08A")
    YELLOW_SH = hexc("#E4B31E")
    BROWN = hexc("#7A4922")
    CHEEK_RED = hexc("#EA362C")
    EAR_TIP = hexc("#201B20")
    GOLD_GLOW = hexc("#FFE866")

    hip_y = -62.0
    sit_drop = 18.0
    shoulder = (44.0, -122.0)
    l_upper, l_fore = 25.0, 23.0
    arm_w = 21.0
    arm_col = YELLOW
    neck = (0.0, -144.0)
    hand_r_px = 11.5
    shadow_rx = 74.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=18.0, arm_l_el=-18.0, arm_r_sh=18.0, arm_r_el=-18.0,
            hand_l="open", hand_r="open",
            spark_glow=0.0, ear_droop=None, curl=0.0, tail_wag=0.3,
        ))
        self.exprs["feisty"] = dict(self.exprs["determined"], brow=-0.85, lid=0.2, mouth="grin")
        self.exprs["glow_proud"] = dict(self.exprs["happy"], brow=-0.15, mouth="smile", spark_glow=1.0, shine=0.8)
        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0, bob=0.0, curl=0.0, spark_glow=0.0, ear_droop=None,
            arm_l_sh=18, arm_l_el=-24, arm_r_sh=18, arm_r_el=-24,
            arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
            arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
            head_tilt=0, head_dy=0, legs_hidden=False,
        )
        P["sit"] = dict(P["stand"], sit=1.0, arm_l_sh=14, arm_l_el=-38, arm_r_sh=14, arm_r_el=-38)
        P["slap_ball"] = dict(
            P["stand"], lean=12, bob=-6, ear_droop=0.12,
            arm_l_sh=24, arm_l_el=-26,
            arm_r_sh=88, arm_r_el=22,
            head_tilt=-8, tail_wag=1.2,
        )
        P["cower_rain"] = dict(
            P["stand"], sit=1.0, lean=8, ear_droop=1.0,
            arm_l_sh=14, arm_l_el=-66, arm_r_sh=14, arm_r_el=-66,
            head_tilt=8, head_dy=8, tail_wag=0.0,
        )
        P["hop_happy"] = dict(
            P["stand"], sit=0.0, bob=-36, lean=-4, ear_droop=-0.18,
            arm_l_sh=142, arm_l_el=14, arm_r_sh=142, arm_r_el=14,
            head_tilt=-6, tail_wag=1.4,
        )
        P["curl_sleep"] = dict(
            P["stand"], curl=1.0, ear_droop=0.85, head_tilt=0, bob=0.0, tail_wag=0.0,
        )
        P["push_ball"] = dict(
            P["stand"], sit=0.0, lean=10, ear_droop=0.22,
            arm_l_sh=26, arm_l_el=-36,
            arm_r_sh=72, arm_r_el=24,
            head_tilt=6, tail_wag=0.2,
        )
        P["perch_glow"] = dict(
            P["stand"], sit=1.0, lean=-2, ear_droop=-0.12, spark_glow=1.0,
            arm_l_sh=16, arm_l_el=-52, arm_r_sh=16, arm_r_el=-52,
            head_tilt=-4, tail_wag=1.0,
        )

    def _compute_ear_droop(self, st: Dict[str, Any]) -> float:
        explicit = st.get("ear_droop")
        if explicit is not None:
            return float(explicit)
        br = st.get("brow", 0.0)
        d = clamp(br * 0.78, -0.25, 1.0)
        if st.get("eyes") in ("sad_closed", "sleep"):
            d = max(d, 0.72)
        if st.get("tears", 0.0) > 0.2 or st.get("sob", 0.0) > 0.2:
            d = max(d, 0.82)
        return d

    def _draw_spark_aura(self, ctx, st: Dict[str, Any], cx: float, cy: float, r: float):
        glow = st.get("spark_glow", 0.0)
        if glow <= 0.02:
            return
        t = st.get("t", 0.0)
        pulse = 1.0 + 0.07 * math.sin(t * 14.0)
        g = cairo.RadialGradient(cx, cy, r * 0.2, cx, cy, r * 1.45 * pulse)
        g.add_color_stop_rgba(0.0, 1.0, 0.96, 0.58, 0.62 * glow)
        g.add_color_stop_rgba(0.55, 1.0, 0.82, 0.22, 0.36 * glow)
        g.add_color_stop_rgba(1.0, 1.0, 0.75, 0.15, 0.0)
        ctx.set_source(g)
        ctx.arc(cx, cy, r * 1.45 * pulse, 0, 2 * math.pi)
        ctx.fill()
        # crisp crackling golden-white lightning bolts radiating around Pikachu!
        bolts = [
            ((-88, -220), (-126, -242), (-112, -264), (-148, -284)),
            ((86, -214), (126, -238), (110, -258), (146, -278)),
            ((-96, -120), (-136, -110), (-124, -88), (-158, -76)),
            ((94, -126), (132, -114), (118, -94), (152, -82)),
        ]
        for pts in bolts:
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            stroke(ctx, lw=7.0, col=hexc("#FFCF2E"), alpha=0.82 * glow)
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            stroke(ctx, lw=3.0, col=(1.0, 1.0, 0.92), alpha=0.95 * glow)

    def _draw_lightning_tail(self, ctx, st: Dict[str, Any], ox: float = -34.0, oy: float = -76.0,
                             rot_deg: float = 0.0, scale: float = 1.0):
        """Iconic jagged Pikachu lightning-bolt tail (brown base + sharp yellow zig-zag blade)!"""
        t = st.get("t", 0.0)
        wag = math.sin(t * 5.2) * 7.5 * st.get("tail_wag", 0.3)
        ctx.save()
        ctx.translate(ox, oy)
        ctx.rotate(math.radians(rot_deg + wag))
        ctx.scale(scale, scale)
        # outer lightning silhouette (extends up-left cleanly from lower back)
        tail_pts = [
            (8, 6),
            (-24, -14),
            (-10, -32),
            (-54, -58),
            (-36, -80),
            (-116, -138),
            (-76, -170),
            (-14, -92),
            (-32, -74),
            (10, -40),
            (-2, -22),
            (20, -6),
        ]
        ctx.move_to(*tail_pts[0])
        for p in tail_pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        # fill yellow then clip brown base patch cleanly inside the silhouette
        ctx.save()
        ctx.clip_preserve()
        fill_only(ctx, self.YELLOW)
        # warm brown tail base section (classic Pikachu mark!)
        ctx.move_to(26, 18)
        ctx.line_to(-32, -10)
        ctx.line_to(-16, -42)
        ctx.line_to(26, -18)
        ctx.close_path()
        fill_only(ctx, self.BROWN)
        # subtle highlight along outer bolt blade
        if st.get("spark_glow", 0.0) > 0.2:
            ctx.move_to(-108, -136)
            ctx.line_to(-76, -162)
            ctx.line_to(-26, -96)
            stroke(ctx, lw=5.0, col=(1.0, 0.99, 0.84), alpha=0.85 * st["spark_glow"])
        ctx.restore()
        # crisp dark outline around whole lightning bolt
        ctx.move_to(*tail_pts[0])
        for p in tail_pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        stroke(ctx, lw=3.4, col=INK)
        ctx.restore()

    def draw_local(self, ctx, st):
        # golden electric aura behind Pikachu when spark_glow > 0!
        self._draw_spark_aura(ctx, st, 0.0, -172.0, 125.0)
        # dedicated cozy curled-up sleeping ball mode for curl_sleep!
        if st.get("curl", 0.0) > 0.5:
            self._draw_curled_sleep(ctx, st)
            if st.get("zzz", 0) > 0.01:
                self.draw_zzz(ctx, st, origin=(75, -165))
            return
        super().draw_local(ctx, st)

    def _draw_curled_sleep(self, ctx, st: Dict[str, Any]):
        """Cozy curled-up sleeping Pikachu showing brown back stripes and wrapped lightning tail!"""
        b = st.get("breath", 0.0)
        ctx.save()
        ctx.scale(1.0, 1.0 + 0.014 * b)
        # curled plump sleeping body oval
        ellipse(ctx, 18, -60, 86, 56)
        fill_ink(ctx, self.YELLOW, lw=3.6)
        # iconic TWO brown horizontal back stripes curved along sleeping back!
        ctx.save()
        ellipse(ctx, 18, -60, 84, 54)
        ctx.clip()
        for sx in (20, 56):
            ctx.move_to(sx - 10, -118)
            ctx.curve_to(sx + 6, -92, sx + 8, -68, sx - 6, -48)
            ctx.line_to(sx + 12, -48)
            ctx.curve_to(sx + 24, -68, sx + 22, -92, sx + 8, -118)
            ctx.close_path()
            fill_ink(ctx, self.BROWN, lw=2.2)
        ctx.restore()
        ellipse(ctx, 18, -60, 86, 56)
        stroke(ctx, lw=3.6, col=INK)
        # lightning tail tucked cozily curled up behind sleeping flank (fits cleanly in silhouette!)
        self._draw_lightning_tail(ctx, st, ox=78, oy=-46, rot_deg=66, scale=0.68)
        # tucked little yellow paw pillow under chin
        ellipse(ctx, -46, -16, 26, 12)
        fill_ink(ctx, self.YELLOW, lw=3.0)
        # cute sleepy head nestled on the left front!
        ctx.save()
        ctx.translate(-32, -30)
        ctx.rotate(math.radians(st.get("head_tilt", 0.0) - 8.0))
        hs = dict(st, eyes=st.get("eyes", "sleep"), ear_droop=0.88)
        self.draw_head(ctx, hs)
        ctx.restore()
        ctx.restore()

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            # cute seated hind paws tucked out forward with 3 toe marks!
            for side in (-1, 1):
                fx, fy = side * 44, -12 + bob
                ellipse(ctx, fx, fy, 28, 13, rot=side * 0.16)
                fill_ink(ctx, self.YELLOW, lw=3.4)
                for k in (-7, 3):
                    line(ctx, fx + side * 6 + k, fy - 5, fx + side * 12 + k, fy + 6, lw=2.2)
            return
        # standing / hopping cute stubby yellow feet!
        for side in (-1, 1):
            fx = side * 34
            fy = -13 + bob
            if bob < -12:
                # joyful dangling hop feet!
                ellipse(ctx, fx + side * 4, fy - 4, 24, 14, rot=side * 0.35)
            else:
                ellipse(ctx, fx + side * 4, fy, 26, 12)
            fill_ink(ctx, self.YELLOW, lw=3.4)
            for k in (-6, 4):
                line(ctx, fx + side * 10 + k, fy - 4, fx + side * 14 + k, fy + 6, lw=2.2)

    def draw_torso(self, ctx, st):
        # Iconic lightning-bolt tail behind body!
        self._draw_lightning_tail(ctx, st, ox=-38, oy=-66, rot_deg=-6, scale=0.95)
        # Cute plump chubby pear-shaped Pikachu body!
        ctx.move_to(-46, -154)
        ctx.curve_to(-68, -124, -76, -74, -64, -36)
        ctx.curve_to(-52, -12, -18, -10, 0, -12)
        ctx.curve_to(18, -10, 52, -12, 64, -36)
        ctx.curve_to(76, -74, 68, -124, 46, -154)
        ctx.close_path()
        ctx.save()
        ctx.clip_preserve()
        fill_only(ctx, self.YELLOW)
        # subtle warm golden lower belly shade
        ellipse(ctx, 0, -22, 68, 26)
        fill_only(ctx, self.YELLOW_SH, 0.52)
        # signature brown back stripes peeking cleanly on the flanks!
        for sy in (-108, -78):
            for side in (-1, 1):
                ellipse(ctx, side * 62, sy, 17, 7.5, rot=side * 0.15)
                fill_ink(ctx, self.BROWN, lw=2.0)
        ctx.restore()
        # crisp outer body ink
        ctx.move_to(-46, -154)
        ctx.curve_to(-68, -124, -76, -74, -64, -36)
        ctx.curve_to(-52, -12, -18, -10, 0, -12)
        ctx.curve_to(18, -10, 52, -12, 64, -36)
        ctx.curve_to(76, -74, 68, -124, 46, -154)
        stroke(ctx, lw=3.6, col=INK)

    def draw_arm_tube(self, ctx, S, E, W):
        # seamless plump yellow stubby Pikachu arms
        tube(ctx, [S, E, W], self.arm_w, self.YELLOW, lw=3.4)

    def draw_hand(self, ctx, shape, side, st):
        # cute tiny rounded yellow paw with 3 tiny fingers
        r = self.hand_r_px
        ellipse(ctx, 0, 9, r, r * 1.1)
        fill_ink(ctx, self.YELLOW, lw=3.2)
        for k in (-5, 0, 5):
            line(ctx, k, 15, k, 20, lw=1.9)

    def _draw_ear(self, ctx, side: int, turn: float, droop: float, t: float, sob: float):
        """Long pointy yellow Pikachu ear with iconic black tip — droops/perks with mood!"""
        bx = side * 36 + turn * 8
        by = -98
        # base perked angle: ~28 deg outward; full droop: ~106 deg outward-downward!
        tremble = math.sin(t * 26.0) * 3.5 * sob
        ang_deg = side * (26.0 + droop * 78.0) + tremble
        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(math.radians(ang_deg))
        # slender leaf-pointed ear path (88px long!)
        bend = droop * 14.0 * side
        ctx.move_to(-15, 6)
        ctx.curve_to(-20, -30, -14 + bend * 0.4, -66, bend, -90)
        ctx.curve_to(14 + bend * 0.4, -66, 20, -30, 15, 6)
        ctx.close_path()
        # clip inside ear to paint crisp diagonal black tip!
        ctx.save()
        ctx.clip_preserve()
        fill_only(ctx, self.YELLOW)
        ctx.move_to(-28, -56)
        ctx.curve_to(0, -63, 12, -55, 28, -58)
        ctx.line_to(32, -104)
        ctx.line_to(-32, -104)
        ctx.close_path()
        fill_only(ctx, self.EAR_TIP)
        ctx.restore()
        # crisp warm-ink outline around ear (open slightly at base so it merges into scalp!)
        ctx.move_to(-15, 4)
        ctx.curve_to(-20, -30, -14 + bend * 0.4, -66, bend, -90)
        ctx.curve_to(14 + bend * 0.4, -66, 20, -30, 15, 4)
        stroke(ctx, lw=3.5, col=INK)
        ctx.restore()

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 18.0
        droop = self._compute_ear_droop(st)
        t = st.get("t", 0.0)
        sob = st.get("sob", 0.0)

        # draw ears behind head silhouette
        for side in (-1, 1):
            self._draw_ear(ctx, side, turn, droop, t, sob)

        # iconic chubby-cheeked rounded Pikachu head (seamless soft neck blend into plump body!)
        hx = turn * 4
        ctx.move_to(hx - 62, -54)
        ctx.curve_to(hx - 66, -100, hx - 38, -118, hx, -118)
        ctx.curve_to(hx + 38, -118, hx + 66, -100, hx + 62, -54)
        ctx.curve_to(hx + 74, -24, hx + 56, 2, hx, 4)
        ctx.curve_to(hx - 56, 2, hx - 74, -24, hx - 62, -54)
        ctx.close_path()
        fill_only(ctx, self.YELLOW)
        # outline cheeks & dome while keeping center throat soft & seamless (like real Pikachu!)
        ctx.move_to(hx - 36, 0)
        ctx.curve_to(hx - 64, -8, hx - 72, -30, hx - 62, -54)
        ctx.curve_to(hx - 66, -100, hx - 38, -118, hx, -118)
        ctx.curve_to(hx + 38, -118, hx + 66, -100, hx + 62, -54)
        ctx.curve_to(hx + 72, -30, hx + 64, -8, hx + 36, 0)
        stroke(ctx, lw=3.6, col=INK)

        # soft forehead highlight
        ellipse(ctx, hx - 12, -94, 24, 10, rot=-0.2)
        fill_only(ctx, self.YELLOW_HI, 0.55)

        # ICONIC RED ELECTRIC CHEEKS (+ warm golden spark glow when spark_glow > 0!)
        glow = st.get("spark_glow", 0.0)
        for side in (-1, 1):
            chx = fx + side * 44
            chy = -36
            if glow > 0.05:
                cg = cairo.RadialGradient(chx, chy, 4, chx, chy, 36)
                cg.add_color_stop_rgba(0.0, 1.0, 0.95, 0.52, 0.92 * glow)
                cg.add_color_stop_rgba(0.5, 1.0, 0.72, 0.18, 0.55 * glow)
                cg.add_color_stop_rgba(1.0, 1.0, 0.65, 0.10, 0.0)
                ctx.set_source(cg)
                ctx.arc(chx, chy, 36, 0, 2 * math.pi)
                ctx.fill()
            cheek_col = mix(self.CHEEK_RED, hexc("#FF9E2C"), 0.45 * glow)
            ellipse(ctx, chx, chy, 15.5, 15.0)
            fill_ink(ctx, cheek_col, lw=2.4)
            if glow > 0.2:
                ellipse(ctx, chx, chy, 7.5, 7.5)
                fill_only(ctx, (1.0, 0.98, 0.78), 0.85 * glow)
                # tiny crisp spark flicks from cheeks!
                ctx.move_to(chx + side * 12, chy - 4)
                ctx.line_to(chx + side * 26, chy - 12)
                ctx.line_to(chx + side * 20, chy - 2)
                ctx.line_to(chx + side * 34, chy - 6)
                stroke(ctx, lw=2.8, col=(1.0, 0.98, 0.72), alpha=0.95 * glow)
            elif st["blush"] > 0.1:
                ellipse(ctx, chx - 3, chy - 3, 5, 3)
                fill_only(ctx, (1.0, 0.86, 0.86), 0.55 * st["blush"])

        # big shiny adorable Pikachu eyes!
        eo, shape = st["eye_open"], st["eyes"]
        br = st["brow"]
        for side in (-1, 1):
            cx, cy = fx + side * 26, -62
            er = 13.5
            if shape == "happy":
                ctx.move_to(cx - 12, cy + 4)
                ctx.curve_to(cx - 4, cy - 11, cx + 4, cy - 11, cx + 12, cy + 4)
                stroke(ctx, lw=4.2)
            elif shape in ("sad_closed", "sleep"):
                ctx.move_to(cx - 12, cy - 2)
                ctx.curve_to(cx - 4, cy + 10, cx + 4, cy + 10, cx + 12, cy - 2)
                stroke(ctx, lw=4.0)
            elif eo < 0.14:
                line(ctx, cx - 12, cy + 3, cx + 12, cy + 3, lw=3.8)
            else:
                ery = er * max(0.0, eo)
                ecy = cy + (er - ery)
                ps = clamp(st["pupil_s"], 0.55, 1.35)
                px = cx + st["pupil_x"] * 5.0
                py = ecy + st["pupil_y"] * 4.5
                # glossy black Pikachu eye orb with big sparkling catchlight!
                ctx.save()
                ellipse(ctx, cx, ecy, er, ery)
                ctx.clip_preserve()
                fill_only(ctx, hexc("#1D171B"))
                # subtle warm dark-brown bottom iris glow
                ellipse(ctx, px, py + 4 * ps, 6.5 * ps, 4.5 * ps)
                fill_only(ctx, hexc("#4A2E20"), 0.45)
                # big iconic white Pikachu catchlight top-inner!
                sh = 1.0 + 0.35 * st["shine"]
                ellipse(ctx, px - side * 3.5, py - 4.2, 4.6 * sh * ps, 5.2 * sh * ps)
                fill_only(ctx, (1.0, 1.0, 1.0), 0.98)
                if st["shine"] > 0.15:
                    ellipse(ctx, px + side * 4.0, py + 4.0, 2.8 * st["shine"], 2.8 * st["shine"])
                    fill_only(ctx, (1.0, 1.0, 1.0), min(1.0, st["shine"]))
                # eyelid droop (yellow skin lid slanted by brow)
                lid = st["lid"]
                if lid > 0.02:
                    iy = ecy - ery + ery * 2.0 * lid * (1.0 - 0.55 * br)
                    oy = ecy - ery + ery * 2.0 * lid * (1.0 + 0.55 * br)
                    ix, ox = cx - side * (er + 3), cx + side * (er + 3)
                    ctx.move_to(ix, ecy - ery - 4)
                    ctx.line_to(ix, iy)
                    ctx.line_to(ox, oy)
                    ctx.line_to(ox, ecy - ery - 4)
                    ctx.close_path()
                    fill_only(ctx, self.YELLOW)
                    line(ctx, ix, iy, ox, oy, lw=3.0)
                ctx.restore()
                ellipse(ctx, cx, ecy, er, ery)
                stroke(ctx, lw=2.2, col=INK)
            # expressive brow accent when strongly emotional (feisty / worried / crying!)
            if abs(br) > 0.22:
                by = cy - er - 6.0
                line(ctx, cx - side * 11, by - 6.5 * br, cx + side * 11, by + 5.0 * br,
                     lw=3.2, col=INK)

        # cute tiny inverted-triangle black nose!
        nx, ny = fx, -48
        ctx.move_to(nx - 4.2, ny - 2.2)
        ctx.line_to(nx + 4.2, ny - 2.2)
        ctx.line_to(nx, ny + 2.8)
        ctx.close_path()
        fill_only(ctx, INK)

        # iconic cute Pikachu ":3" / expressive mouth!
        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "smile_closed", "frown", "wavy"):
            m = "talk"
        my = -32.0
        red, pink = hexc("#D84242"), hexc("#F58C92")
        if m in ("smile", "grin"):
            w = 18.0 if m == "grin" else 14.5
            h = 16.0 if m == "grin" else 12.0
            ctx.move_to(fx - w, my - 3)
            ctx.curve_to(fx - 7, my + 2, fx, my - 2, fx, my - 4)
            ctx.curve_to(fx, my - 2, fx + 7, my + 2, fx + w, my - 3)
            ctx.curve_to(fx + w * 0.72, my + h, fx - w * 0.72, my + h, fx - w, my - 3)
            ctx.close_path()
            fill_ink(ctx, red, lw=2.5)
            ellipse(ctx, fx, my + h * 0.58, w * 0.48, h * 0.28)
            fill_only(ctx, pink)
        elif m in ("smile_closed", "neutral"):
            # classic adorable ":3" w-shape Pikachu mouth!
            ctx.move_to(fx - 15, my - 2)
            ctx.curve_to(fx - 8, my + 7, fx - 2, my + 4, fx, my - 2)
            ctx.curve_to(fx + 2, my + 4, fx + 8, my + 7, fx + 15, my - 2)
            stroke(ctx, lw=2.9)
        elif m == "frown":
            ctx.move_to(fx - 12, my + 6)
            ctx.curve_to(fx - 4, my - 4, fx + 4, my - 4, fx + 12, my + 6)
            stroke(ctx, lw=2.9)
        elif m == "wavy":
            pts = [(fx - 14 + i * 3.5, my + (3.0 if i % 2 else -3.0)) for i in range(9)]
            smooth_path(ctx, pts)
            stroke(ctx, lw=2.8)
        elif m == "o":
            ellipse(ctx, fx, my + 2, 7.5, 9.5)
            fill_ink(ctx, red, lw=2.5)
        elif m == "cry":
            ctx.move_to(fx - 16, my - 3)
            ctx.line_to(fx + 16, my - 3)
            ctx.curve_to(fx + 12, my + 16, fx - 12, my + 16, fx - 16, my - 3)
            ctx.close_path()
            fill_ink(ctx, red, lw=2.5)
        elif m == "talk":
            ellipse(ctx, fx, my + 2, 10, 3 + 9 * talk)
            fill_ink(ctx, red, lw=2.5)
        else:
            line(ctx, fx - 10, my, fx + 10, my, lw=2.8)

        # tears & sweat
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 24, -48, -48 + 95 * st["tears"], 11, t,
                            alpha=min(1.0, st["tears"] * 1.5))
        sweat_drop(ctx, 64, -96, 10, st["sweat"])

    def draw_lying(self, ctx, st):
        self._draw_curled_sleep(ctx, st)


# ---------------------------------------------------------------------------
# 3. YOUNG TRAINER (Sweet frail boy in light-blue hospital pajamas!)
# ---------------------------------------------------------------------------
class YoungTrainer(Biped):
    name = "young_trainer"
    SKIN = hexc("#FCE6D4")
    HAIR = hexc("#6E442B")
    HAIR_HI = hexc("#8A5B3E")
    PJ = hexc("#B0D9F2")
    PJ_STRIPE = hexc("#8CC0E3")
    PJ_COLLAR = hexc("#F6FAFD")
    SOCK = hexc("#EBF3FA")
    SLIPPER = hexc("#7BAED4")

    hip_y = -212.0
    sit_drop = 128.0
    shoulder = (50.0, -376.0)
    l_upper, l_fore = 68.0, 64.0
    arm_w = 24.0
    arm_col = PJ
    neck = (0.0, -392.0)
    hand_r_px = 14.5

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
            hand_l="open", hand_r="open", bed_blanket=0.0,
        ))
        P = self.poses
        P["stand"] = dict(
            sit=0.0, lie=0.0, lean=0.0, bed_blanket=0.0,
            arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
            arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
            arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
            head_tilt=0, head_dy=0, legs_hidden=False,
        )
        P["sit_bed"] = dict(
            P["stand"], sit=1.0, bed_blanket=0.0, lean=-2,
            arm_l_sh=16, arm_l_el=-34, arm_r_sh=16, arm_r_el=-34,
            head_tilt=3,
        )
        P["hold_taped_ball"] = dict(
            P["stand"], sit=1.0, bed_blanket=0.0, lean=4,
            arm_l_sh=18, arm_l_el=-48,
            arm_r_sh=24, arm_r_el=56,
            prop_r="pokeball_taped", prop_r_rot=0, head_tilt=5,
        )
        P["whisper_soft"] = dict(
            P["stand"], sit=1.0, bed_blanket=0.0, lean=8,
            arm_l_sh=28, arm_l_el=-76,
            arm_r_sh=22, arm_r_el=52,
            prop_r="pokeball_taped", prop_r_rot=-6, head_tilt=10, head_dy=4,
        )
        P["lie"] = dict(P["stand"], lie=1.0)

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        ellipse(ctx, side * 9, 8, 5.5, 9, rot=-side * 0.55)
        fill_ink(ctx, self.SKIN, lw=2.6)
        ellipse(ctx, 0, 14, r * 0.9, r * 1.1)
        fill_ink(ctx, self.SKIN, lw=2.8)
        for k in (-4, 0, 4):
            line(ctx, k, 22, k, 28, lw=1.8)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            # seated cozy cross-legged / tucked pajama legs with cozy white hospital socks!
            for side in (-1, 1):
                knee = (side * 66, -34 + bob)
                foot = (-side * 12, -16 + bob)
                tube(ctx, [(side * 22, -78 + bob), knee], 26, self.PJ)
                tube(ctx, [knee, foot], 23, self.PJ)
            for side in (-1, 1):
                ellipse(ctx, -side * 20, -14 + bob, 24, 12)
                fill_ink(ctx, self.SOCK, lw=2.6)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 22, -206 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 92, hip[1] + d1[1] * 92)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 92, knee[1] + d2[1] * 92)
            tube(ctx, [hip, knee, ankle], 24, self.PJ)
            ellipse(ctx, ankle[0] + side * 8, ankle[1] + 3, 30, 13)
            fill_ink(ctx, self.SLIPPER, lw=2.8)

    def draw_torso(self, ctx, st):
        # neck column bridging seamlessly into head
        ctx.rectangle(-13, -412, 26, 36)
        fill_ink(ctx, self.SKIN)
        # pajama hips
        ctx.rectangle(-48, -244, 96, 40)
        fill_ink(ctx, self.PJ)
        # cozy striped light-blue hospital pajama shirt!
        ctx.move_to(-44, -388)
        ctx.curve_to(-56, -384, -60, -366, -58, -338)
        ctx.line_to(-54, -238)
        ctx.curve_to(-22, -232, 22, -232, 54, -238)
        ctx.line_to(58, -338)
        ctx.curve_to(60, -366, 56, -384, 44, -388)
        ctx.close_path()
        ctx.save()
        ctx.clip_preserve()
        fill_only(ctx, self.PJ)
        for sx in (-38, -20, -2, 16, 34):
            ctx.rectangle(sx, -392, 6, 162)
            fill_only(ctx, self.PJ_STRIPE, 0.72)
        ctx.restore()
        ctx.move_to(-44, -388)
        ctx.curve_to(-56, -384, -60, -366, -58, -338)
        ctx.line_to(-54, -238)
        ctx.curve_to(-22, -232, 22, -232, 54, -238)
        ctx.line_to(58, -338)
        ctx.curve_to(60, -366, 56, -384, 44, -388)
        ctx.close_path()
        stroke(ctx, lw=3.4, col=INK)
        # center placket + 3 gentle white buttons + white pajama collar
        line(ctx, 0, -364, 0, -236, lw=2.4, col=INK)
        for by in (-342, -306, -270):
            ellipse(ctx, 7, by, 4.2, 4.2)
            fill_ink(ctx, self.PJ_COLLAR, lw=1.8)
        for side in (-1, 1):
            ctx.move_to(0, -364)
            ctx.line_to(side * 34, -392)
            ctx.line_to(side * 42, -366)
            ctx.close_path()
            fill_ink(ctx, self.PJ_COLLAR, lw=2.6)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 18.0
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 66 + turn * 6, -78, 13, 17)
            fill_ink(ctx, self.SKIN)
        # gentle oval boy face
        ellipse(ctx, turn * 4, -84, 66, 72)
        fill_ink(ctx, self.SKIN)
        # tousled warm brown hair with soft bangs + gentle cowlick!
        ctx.move_to(-70 + turn * 4, -76)
        ctx.curve_to(-78, -144, -40, -168, 0 + turn * 4, -168)
        ctx.curve_to(44, -168, 78, -142, 70 + turn * 4, -76)
        ctx.line_to(58 + turn * 4, -104)
        ctx.line_to(40 + fx * 0.6, -124)
        ctx.line_to(22 + fx * 0.8, -102)
        ctx.line_to(2 + fx * 0.9, -126)
        ctx.line_to(-18 + fx * 0.8, -100)
        ctx.line_to(-38 + fx * 0.6, -122)
        ctx.line_to(-58 + turn * 4, -102)
        ctx.close_path()
        fill_ink(ctx, self.HAIR, lw=3.2)
        # soft chestnut hair highlight + cute cowlick tuft
        ctx.move_to(-34 + turn * 4, -146)
        ctx.curve_to(-10 + turn * 4, -158, 18 + turn * 4, -158, 38 + turn * 4, -144)
        stroke(ctx, lw=4.5, col=self.HAIR_HI, alpha=0.65)
        ctx.move_to(16 + turn * 4, -164)
        ctx.curve_to(28 + turn * 4, -182, 42 + turn * 4, -184, 50 + turn * 4, -172)
        stroke(ctx, lw=4.0, col=self.HAIR)
        # kind gentle eyes + soft nose + warm gentle mouth
        _draw_anime_eyes(ctx, st, fx, sep=24.0, cy=-82.0, rx=14.5, ry=17.5,
                         iris_col=hexc("#6A4730"), skin_col=self.SKIN, brow_col=self.HAIR,
                         brow_lw=3.2, lash_lw=3.2, brow_gap=6.5)
        nx = fx * 1.1
        ctx.move_to(nx - 2, -68)
        ctx.line_to(nx + 4, -61)
        ctx.line_to(nx - 1, -59)
        stroke(ctx, lw=2.3)
        _draw_anime_mouth(ctx, st, fx * 1.1, y=-38.0, scale=0.92)
        blush(ctx, fx - 38, -56, 12, 6, 0.30 + st["blush"] * 0.7)
        blush(ctx, fx + 38, -56, 12, 6, 0.30 + st["blush"] * 0.7)
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 24, -64, -64 + 120 * st["tears"], 11, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.5))
        sweat_drop(ctx, 72, -132, 9.5, st["sweat"])

    def draw_lying(self, ctx, st):
        """Resting peacefully in hospital bed: plump white pillow + light-blue quilt + optional held Pokéball!"""
        ctx.save()
        b = st.get("breath", 0.0)
        # mattress pad
        ctx.rectangle(-250, -34, 500, 52)
        fill_ink(ctx, hexc("#F6F4EE"), lw=3.2)
        # fluffy white hospital pillow on right/left
        ellipse(ctx, 165, -56, 74, 34)
        fill_ink(ctx, hexc("#FFFFFF"), lw=3.2)
        # boy's head resting softly on the pillow (tilted gently left toward room/Pikachu!)
        ctx.save()
        ctx.translate(158, -36)
        ctx.rotate(math.radians(66 + st.get("head_tilt", 0.0) * 0.4))
        ctx.scale(0.95, 0.95)
        hs = dict(st, head_turn=0.0)
        self.draw_head(ctx, hs)
        ctx.restore()
        # cozy sky-blue hospital blanket covering body with gentle breathing rise
        ctx.move_to(-240, -30)
        ctx.curve_to(-210, -104 - 4 * b, 75, -108 - 4 * b, 108, -36)
        ctx.line_to(114, 14)
        ctx.line_to(-244, 14)
        ctx.close_path()
        fill_ink(ctx, hexc("#98C9EA"), lw=3.4)
        # crisp folded white sheet edge at chest
        ctx.move_to(74, -84 - 4 * b)
        ctx.curve_to(96, -68, 106, -48, 108, -32)
        ctx.line_to(84, -22)
        ctx.curve_to(80, -44, 72, -62, 54, -78 - 4 * b)
        ctx.close_path()
        fill_ink(ctx, hexc("#FFFFFF"), lw=2.8)
        # optional taped Pokéball resting lovingly in his hand on the blanket!
        prop = st.get("prop_r") or st.get("prop_l")
        if prop and prop in PROPS:
            ctx.save()
            ctx.translate(18, -108)
            PROPS[prop](ctx)
            ctx.restore()
            # little pajama cuff + hand gently resting beside the taped Pokéball
            tube(ctx, [(68, -74), (36, -86)], 20, self.PJ)
            ellipse(ctx, 32, -88, 14, 12)
            fill_ink(ctx, self.SKIN, lw=2.6)
        ctx.restore()
        if st.get("zzz", 0) > 0.01:
            self.draw_zzz(ctx, st, origin=(140, -195))


# ---------------------------------------------------------------------------
# 4. PROFESSOR OAK (Kindly iconic silver-haired Pokémon Professor!)
# ---------------------------------------------------------------------------
class ProfOak(Biped):
    name = "prof_oak"
    SKIN = hexc("#F2C9A8")
    HAIR = hexc("#B5BCC6")
    HAIR_HI = hexc("#D6DCE4")
    BROW = hexc("#88909C")
    COAT = hexc("#FAF9F5")
    COAT_SH = hexc("#E3E7EE")
    POLO = hexc("#8D2C3C")
    POLO_D = hexc("#6B1E2C")
    PANTS = hexc("#B99B72")
    SHOE = hexc("#5B3A26")

    hip_y = -265.0
    sit_drop = 152.0
    shoulder = (68.0, -478.0)
    l_upper, l_fore = 96.0, 90.0
    arm_w = 32.0
    arm_col = COAT
    neck = (0.0, -496.0)
    hand_r_px = 19.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
            hand_l="open", hand_r="open",
        ))
        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
            arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
            arm_l_back=False, arm_r_back=False, hand_l="open", hand_r="open",
            head_tilt=0, head_dy=0, legs_hidden=False,
        )
        P["hold_ball"] = dict(
            P["stand"], lean=3,
            arm_l_sh=12, arm_l_el=-16,
            arm_r_sh=18, arm_r_el=68,
            prop_r="pokeball_taped", prop_r_rot=0, head_tilt=-3,
        )
        P["surprised_look"] = dict(
            P["stand"], lean=-5,
            arm_l_sh=26, arm_l_el=76, hand_l="open",
            arm_r_sh=22, arm_r_el=78, hand_r="open",
            prop_r="pokeball_glow", prop_r_rot=0, head_tilt=-5,
        )

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        ellipse(ctx, side * 12, 9, 7, 11, rot=-side * 0.55)
        fill_ink(ctx, self.SKIN, lw=2.8)
        ellipse(ctx, 0, 16, r * 0.92, r * 1.1)
        fill_ink(ctx, self.SKIN, lw=3.0)
        for k in (-6, 0, 6):
            line(ctx, k, 25, k, 32, lw=2.0)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            for side in (-1, 1):
                tube(ctx, [(side * 30, -118 + bob), (side * 58, -56 + bob), (side * 46, -14 + bob)], 30, self.PANTS)
                ellipse(ctx, side * 52, -12 + bob, 40, 16)
                fill_ink(ctx, self.SHOE)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 30, -260 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 118, hip[1] + d1[1] * 118)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 120, knee[1] + d2[1] * 120)
            tube(ctx, [hip, knee, ankle], 30, self.PANTS)
            ellipse(ctx, ankle[0] + side * 12, ankle[1] + 4, 44, 17)
            fill_ink(ctx, self.SHOE)

    def draw_torso(self, ctx, st):
        # solid neck extending into head
        ctx.rectangle(-18, -518, 36, 40)
        fill_ink(ctx, self.SKIN)
        # khaki trousers top
        ctx.rectangle(-62, -290, 124, 52)
        fill_ink(ctx, self.PANTS)
        # iconic burgundy polo shirt underneath lab coat
        ctx.move_to(-56, -490)
        ctx.line_to(56, -490)
        ctx.line_to(62, -268)
        ctx.line_to(-62, -268)
        ctx.close_path()
        fill_ink(ctx, self.POLO)
        # polo collar + placket + 2 buttons
        for side in (-1, 1):
            ctx.move_to(0, -456)
            ctx.line_to(side * 32, -490)
            ctx.line_to(side * 40, -464)
            ctx.close_path()
            fill_ink(ctx, self.POLO_D, lw=2.6)
        line(ctx, 0, -456, 0, -404, lw=2.4, col=INK)
        for by in (-440, -418):
            ellipse(ctx, 0, by, 3.6, 3.6)
            fill_ink(ctx, hexc("#E8D6C8"), lw=1.6)
        # crisp white open lab coat panels + notched lapels + pockets!
        for side in (-1, 1):
            ctx.move_to(side * 22, -492)
            ctx.line_to(side * 72, -492)
            ctx.curve_to(side * 82, -482, side * 82, -450, side * 78, -400)
            ctx.line_to(side * 86, -182)
            ctx.line_to(side * 24, -182)
            ctx.line_to(side * 20, -340)
            ctx.close_path()
            fill_ink(ctx, self.COAT, lw=3.4)
            # lapel fold
            ctx.move_to(side * 22, -492)
            ctx.line_to(side * 48, -456)
            ctx.line_to(side * 28, -444)
            ctx.line_to(side * 44, -416)
            ctx.line_to(side * 22, -372)
            ctx.close_path()
            fill_ink(ctx, self.COAT_SH, lw=2.4)
            # lower lab coat pocket
            px = 36 if side > 0 else -72
            ctx.rectangle(px, -296, 36, 44)
            fill_ink(ctx, self.COAT_SH, lw=2.4)
        # little pen tucked in left breast pocket!
        ctx.rectangle(36, -424, 28, 30)
        fill_ink(ctx, self.COAT_SH, lw=2.2)
        line(ctx, 44, -424, 44, -438, lw=4.0, col=hexc("#2D6CC0"))

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 18.0
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 72 + turn * 6, -92, 14, 20)
            fill_ink(ctx, self.SKIN)
        # kindly strong professor jaw/face
        ctx.move_to(-68 + turn * 4, -108)
        ctx.curve_to(-72, -172, -38, -186, 0 + turn * 4, -186)
        ctx.curve_to(38, -186, 72, -172, 68 + turn * 4, -108)
        ctx.curve_to(68, -44, 42, -16, 0 + turn * 4, -14)
        ctx.curve_to(-42, -16, -68, -44, -68 + turn * 4, -108)
        ctx.close_path()
        fill_ink(ctx, self.SKIN, lw=3.4)
        # iconic swept silver-grey Prof. Oak hair with signature tousled side tufts!
        ctx.move_to(-76 + turn * 4, -84)
        ctx.line_to(-92 + turn * 4, -108)
        ctx.curve_to(-96, -154, -68, -200, -8 + turn * 4, -204)
        ctx.curve_to(58, -204, 96, -154, 92 + turn * 4, -108)
        ctx.line_to(76 + turn * 4, -84)
        ctx.line_to(64 + turn * 4, -134)
        ctx.curve_to(42, -158, 14, -162, -6 + fx * 0.7, -144)
        ctx.line_to(-24 + fx * 0.6, -160)
        ctx.curve_to(-46, -156, -62, -144, -64 + turn * 4, -130)
        ctx.close_path()
        fill_ink(ctx, self.HAIR, lw=3.2)
        # bright silver hair sweep lines
        ctx.move_to(-44 + turn * 4, -174)
        ctx.curve_to(-8 + turn * 4, -186, 26 + turn * 4, -184, 52 + turn * 4, -166)
        stroke(ctx, lw=4.5, col=self.HAIR_HI, alpha=0.8)
        # kindly eyes + warm thick silver eyebrows!
        _draw_anime_eyes(ctx, st, fx, sep=27.0, cy=-104.0, rx=14.5, ry=17.0,
                         iris_col=hexc("#4A443C"), skin_col=self.SKIN, brow_col=self.BROW,
                         brow_lw=6.0, lash_lw=3.2, brow_gap=7.5)
        # subtle warm laugh/age cheek lines near eyes & nose
        for side in (-1, 1):
            line(ctx, fx + side * 44, -102, fx + side * 52, -98, lw=1.8, col=hexc("#C49674"), alpha=0.75)
            line(ctx, fx + side * 26, -64, fx + side * 34, -44, lw=1.8, col=hexc("#C49674"), alpha=0.65)
        # kindly distinct professor nose
        nx = fx * 1.15
        ctx.move_to(nx - 3, -94)
        ctx.curve_to(nx + 10, -84, nx + 10, -72, nx - 2, -70)
        stroke(ctx, lw=2.8)
        _draw_anime_mouth(ctx, st, fx * 1.1, y=-44.0, scale=1.0)
        blush(ctx, fx - 44, -76, 13, 6, st["blush"])
        blush(ctx, fx + 44, -76, 13, 6, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 27, -86, -86 + 130 * st["tears"], 12, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.5))
        sweat_drop(ctx, 84, -152, 11, st["sweat"])

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# Auto-register Pokémon props & cast into toon_cast on import
# ---------------------------------------------------------------------------
POKE_CAST = {
    "ash": Ash,
    "pikachu": Pikachu,
    "young_trainer": YoungTrainer,
    "prof_oak": ProfOak,
}

PROPS.update(POKE_PROPS)
CAST.update(POKE_CAST)
