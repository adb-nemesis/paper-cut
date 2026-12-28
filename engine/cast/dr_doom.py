#!/usr/bin/env python3
"""
engine/cast/dr_doom.py — Procedural on-model Dr. Doom (masked + unmasked Tony/Victor face!),
TonyVictor (lab scientist / cabin dad), DoomWife, DoomSon, YoungVictor, LatveriaChild (incl. Morgan), and props.
"""
from __future__ import annotations

import math

from toon_cast import Biped
from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, limb_dir,
                      line, smooth_path, stroke, tear_stream, teardrop, tube)


# ---------------------------------------------------------------------------
# shared Tony / Victor bearded face (identical face for unmasked Doom & Tony!)
# ---------------------------------------------------------------------------
def _draw_tony_face(ctx, st, fx: float, *, scar: float = 0.0, glasses: bool = False, in_hood: bool = False):
    skin = hexc("#F4CFAF")
    hair = hexc("#3A251B")
    turn = clamp(st["head_turn"], -1, 1)
    if not in_hood:
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 70 + turn * 6, -98, 15, 20)
            fill_ink(ctx, skin)
    # face oval
    ellipse(ctx, turn * 4, -104, 68, 82)
    fill_ink(ctx, skin)
    # hair top (styled Tony Stark sweep!)
    if not in_hood:
        ctx.move_to(-72 + turn * 4, -108)
        ctx.curve_to(-80, -182, -40, -206, 0 + turn * 4, -204)
        ctx.curve_to(48, -206, 80, -180, 72 + turn * 4, -108)
        ctx.line_to(60 + turn * 4, -142)
        ctx.curve_to(38, -168, 8, -172, -16 + fx, -154)
        ctx.curve_to(-38, -168, -56, -158, -62 + turn * 4, -138)
        ctx.close_path()
        fill_ink(ctx, hair)
    else:
        # hairline visible inside Doom's hood!
        ctx.move_to(-64 + turn * 4, -136)
        ctx.curve_to(-52, -184, 52, -184, 64 + turn * 4, -136)
        ctx.curve_to(36, -156, -36, -156, -64 + turn * 4, -136)
        ctx.close_path()
        fill_ink(ctx, hair, lw=2.6)
    # iconic Tony Stark goatee + mustache!
    ctx.move_to(fx - 40, -68)
    ctx.curve_to(fx - 44, -28, fx - 24, -18, fx, -18)
    ctx.curve_to(fx + 24, -18, fx + 44, -28, fx + 40, -68)
    ctx.curve_to(fx + 22, -78, fx - 22, -78, fx - 40, -68)
    ctx.close_path()
    fill_ink(ctx, hair, lw=2.4)
    # open mouth skin patch inside goatee
    ellipse(ctx, fx, -48, 26, 15)
    fill_only(ctx, skin)
    # mustache arch
    ctx.move_to(fx - 30, -62)
    ctx.curve_to(fx - 12, -74, fx + 12, -74, fx + 30, -62)
    ctx.curve_to(fx + 14, -56, fx - 14, -56, fx - 30, -62)
    ctx.close_path()
    fill_only(ctx, hair)
    # eyes & brows
    eo, shape = st["eye_open"], st["eyes"]
    for side in (-1, 1):
        cx, cy, rx, ry = fx + side * 26, -112, 16, 20
        if shape == "happy":
            ctx.move_to(cx - 12, cy + 5)
            ctx.curve_to(cx - 4, cy - 10, cx + 4, cy - 10, cx + 12, cy + 5)
            stroke(ctx, lw=3.8)
        elif shape in ("sad_closed", "sleep"):
            ctx.move_to(cx - 12, cy - 2)
            ctx.curve_to(cx - 4, cy + 9, cx + 4, cy + 9, cx + 12, cy - 2)
            stroke(ctx, lw=3.8)
        elif eo < 0.15:
            line(ctx, cx - 12, cy + 4, cx + 12, cy + 4, lw=3.4)
        else:
            ery = ry * max(0.0, eo)
            ecy = cy + (ry - ery)
            ellipse(ctx, cx, ecy, rx, ery)
            fill_ink(ctx, (1, 1, 1), lw=2.8)
            ps = st["pupil_s"] * (1 + 0.25 * st["shine"])
            px = cx + st["pupil_x"] * 7 - side * 2
            py = ecy + 2 + st["pupil_y"] * 6
            ctx.save()
            ellipse(ctx, cx, ecy, rx - 1.5, ery - 1.5)
            ctx.clip()
            ellipse(ctx, px, py, 6.2 * ps, 7.6 * ps)
            fill_only(ctx, INK)
            if st["shine"] > 0.05:
                ellipse(ctx, px - 2 * ps, py - 3 * ps, 2.3 * ps, 2.8 * ps)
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
                fill_only(ctx, skin)
                line(ctx, ix, iy, ox, oy, lw=2.6)
            ctx.restore()
            ellipse(ctx, cx, ecy, rx, ery)
            stroke(ctx, lw=2.8)
        br = st["brow"]
        line(ctx, cx - side * 14, cy - ry - 7 - 7 * br, cx + side * 14, cy - ry - 7 + 6 * br, lw=4.2, col=hair)
    if glasses:
        for side in (-1, 1):
            ellipse(ctx, fx + side * 26, -112, 22, 22)
            stroke(ctx, lw=2.8, col=hexc("#4A3E36"))
        line(ctx, fx - 4, -114, fx + 4, -114, lw=2.8, col=hexc("#4A3E36"))
    # lab accident burn scar across right eye & cheek!
    if scar > 0.3:
        ctx.move_to(fx + 14, -138)
        ctx.line_to(fx + 32, -104)
        ctx.line_to(fx + 22, -88)
        ctx.line_to(fx + 40, -68)
        stroke(ctx, lw=5.0, col=hexc("#C64A48"), alpha=0.85)
        line(ctx, fx + 24, -116, fx + 38, -110, lw=2.4, col=hexc("#9A3230"), alpha=0.8)
    # nose
    ctx.move_to(fx - 3, -98)
    ctx.curve_to(fx + 8, -90, fx + 8, -80, fx - 2, -78)
    stroke(ctx, lw=2.8)
    # mouth
    m = st["mouth"]
    red, y = hexc("#CC403A"), -48
    if m in ("smile", "grin"):
        w = 24 if m == "grin" else 20
        ctx.move_to(fx - w, y - 4)
        ctx.curve_to(fx - 8, y, fx + 8, y, fx + w, y - 4)
        ctx.curve_to(fx + w * 0.7, y + 16, fx - w * 0.7, y + 16, fx - w, y - 4)
        ctx.close_path()
        fill_ink(ctx, red, lw=2.6)
    elif m == "smile_closed":
        ctx.move_to(fx - 18, y - 4)
        ctx.curve_to(fx - 6, y + 6, fx + 6, y + 6, fx + 18, y - 4)
        stroke(ctx, lw=3.0)
    elif m == "o":
        ellipse(ctx, fx, y, 9, 12)
        fill_ink(ctx, red, lw=2.6)
    elif m == "cry":
        ctx.move_to(fx - 20, y - 4)
        ctx.line_to(fx + 20, y - 4)
        ctx.curve_to(fx + 15, y + 16, fx - 15, y + 16, fx - 20, y - 4)
        ctx.close_path()
        fill_ink(ctx, red, lw=2.6)
    elif m in ("wavy", "frown"):
        ctx.move_to(fx - 15, y + 5)
        ctx.curve_to(fx - 5, y - 4, fx + 5, y - 4, fx + 15, y + 5)
        stroke(ctx, lw=3.0)
    else:
        line(ctx, fx - 14, y, fx + 14, y, lw=3.0)
    blush(ctx, fx - 44, -84, 13, 6, st["blush"])
    blush(ctx, fx + 44, -84, 13, 6, st["blush"])
    if st["tears"] > 0.01:
        for side in (-1, 1):
            tear_stream(ctx, fx + side * 26, -92, -92 + 125 * st["tears"], 12, st.get("t", 0),
                        alpha=min(1, st["tears"] * 1.5))


# ---------------------------------------------------------------------------
# props
# ---------------------------------------------------------------------------
def draw_wood_mask(ctx, s: float = 1.2):
    """Cute smiling wooden toy mask — the hero prop linking Victor's son to Tony's daughter!"""
    ctx.save()
    ctx.scale(s, s)
    wood, rim = hexc("#E4B064"), hexc("#B87E38")
    ctx.move_to(-34, -38)
    ctx.curve_to(-36, -50, 36, -50, 34, -38)
    ctx.line_to(38, 12)
    ctx.curve_to(32, 44, -32, 44, -38, 12)
    ctx.close_path()
    fill_ink(ctx, wood, lw=3.0)
    # wood grain lines
    line(ctx, -20, -34, -18, 28, lw=1.6, col=rim, alpha=0.5)
    line(ctx, 18, -32, 20, 26, lw=1.6, col=rim, alpha=0.5)
    # cute round eye cutouts
    for side in (-1, 1):
        ellipse(ctx, side * 14, -12, 8, 9)
        fill_ink(ctx, hexc("#4A2E1A"), lw=2.2)
    # painted rosy cheeks + warm painted smile!
    for side in (-1, 1):
        ellipse(ctx, side * 22, 6, 7, 4.5)
        fill_only(ctx, hexc("#E87A7A"), 0.75)
    ctx.move_to(-16, 12)
    ctx.curve_to(-6, 26, 6, 26, 16, 12)
    stroke(ctx, lw=3.2, col=hexc("#4A2E1A"))
    ctx.restore()


def draw_iron_mask_held(ctx, s: float = 1.05):
    """Doom's cool grey iron mask held in his hand when unmasked."""
    ctx.save()
    ctx.scale(s, s)
    steel, steel_l, steel_d = hexc("#9DA6B0"), hexc("#C8D0D9"), hexc("#68727E")
    ctx.move_to(-38, -46)
    ctx.line_to(38, -46)
    ctx.line_to(44, 10)
    ctx.line_to(26, 48)
    ctx.line_to(-26, 48)
    ctx.line_to(-44, 10)
    ctx.close_path()
    fill_ink(ctx, steel, lw=3.2)
    ctx.rectangle(-30, -38, 60, 18)
    fill_only(ctx, steel_l, 0.7)
    for side in (-1, 1):
        ctx.rectangle(side * 20 - 11, -18, 22, 14)
        fill_ink(ctx, hexc("#1A171D"), lw=2.2)
    ctx.rectangle(-24, 16, 48, 20)
    fill_ink(ctx, steel_d, lw=2.4)
    for gx in (-14, -5, 5, 14):
        line(ctx, gx, 18, gx, 34, lw=2.4)
    ctx.restore()


def draw_family_photo(ctx, s: float = 1.25):
    """Gold-framed portrait of Victor, his smiling wife, and little son."""
    ctx.save()
    ctx.scale(s, s)
    ctx.rectangle(-58, -46, 116, 92)
    fill_ink(ctx, hexc("#DFB23B"), lw=3.2)
    ctx.rectangle(-48, -36, 96, 72)
    fill_ink(ctx, hexc("#F6E6C2"), lw=2.4)
    # tiny warm portraits: Victor (L), Wife (R), Son (center bottom)
    for cx, cy, r, hair, shirt in (
        (-22, -10, 12, "#3A251B", "#FAF8F2"),
        (22, -10, 12, "#7A3B28", "#DF585C"),
        (0, 6, 10, "#3A251B", "#3DA65C"),
    ):
        ctx.rectangle(cx - r, cy + r - 2, r * 2, 24)
        fill_ink(ctx, hexc(shirt), lw=1.8)
        ellipse(ctx, cx, cy, r, r)
        fill_ink(ctx, hexc("#F4CFAF"), lw=2.0)
        ctx.arc(cx, cy - 2, r, math.pi, 2 * math.pi)
        fill_only(ctx, hexc(hair))
    # hairline glass crack
    ctx.move_to(26, -34)
    ctx.line_to(14, -8)
    ctx.line_to(24, 18)
    stroke(ctx, lw=1.8, col=hexc("#6A5A4A"), alpha=0.7)
    ctx.restore()


def draw_iron_helmet(ctx, s: float = 1.0, rot: float = 0.0):
    """Shattered red-and-gold Iron Man helmet scattered on Doom's wasteland ground."""
    ctx.save()
    ctx.scale(s, s)
    ctx.rotate(math.radians(rot))
    red, gold = hexc("#C6312E"), hexc("#F2C238")
    ellipse(ctx, 0, 0, 32, 38)
    fill_ink(ctx, red, lw=3.0)
    # iconic gold faceplate
    ctx.move_to(-20, -24)
    ctx.line_to(-8, -24)
    ctx.line_to(-4, -14)
    ctx.line_to(4, -14)
    ctx.line_to(8, -24)
    ctx.line_to(20, -24)
    ctx.line_to(24, 6)
    ctx.line_to(14, 28)
    ctx.line_to(-14, 28)
    ctx.line_to(-24, 6)
    ctx.close_path()
    fill_ink(ctx, gold, lw=2.6)
    # dark cracked eye slits
    for side in (-1, 1):
        ctx.rectangle(side * 12 - 7, -4, 14, 6)
        fill_only(ctx, hexc("#262228"))
    # crack across faceplate
    line(ctx, -12, -20, 4, 8, lw=2.2, col=INK)
    ctx.restore()


def draw_locket(ctx, s: float = 1.4):
    ctx.save()
    ctx.scale(s, s)
    ctx.move_to(-12, -40)
    ctx.curve_to(-6, -12, 6, -12, 12, -40)
    stroke(ctx, lw=2.2, col=hexc("#C8D0DA"))
    ellipse(ctx, 0, 2, 19, 23)
    fill_ink(ctx, hexc("#CFD8E3"), lw=2.8)
    ctx.restore()


def draw_hot_mask(ctx, s: float = 1.15):
    ctx.save()
    ctx.scale(s, s)
    ctx.move_to(-42, -50)
    ctx.line_to(42, -50)
    ctx.line_to(48, 12)
    ctx.line_to(28, 54)
    ctx.line_to(-28, 54)
    ctx.line_to(-48, 12)
    ctx.close_path()
    fill_ink(ctx, hexc("#F46B2E"), lw=3.4, ink=hexc("#6E1E0E"))
    ctx.restore()


def draw_folded_cloak(ctx, s: float = 1.2):
    ctx.save()
    ctx.scale(s, s)
    ctx.move_to(-56, -20)
    ctx.curve_to(-20, -34, 20, -34, 56, -20)
    ctx.line_to(64, 28)
    ctx.curve_to(20, 42, -20, 42, -64, 28)
    ctx.close_path()
    fill_ink(ctx, hexc("#1F6E3E"), lw=3.2)
    ctx.restore()


def draw_lab_machine(ctx, s: float = 1.0, active: float = 1.0, t: float = 0.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.rectangle(-220, 0, 440, 28)
    fill_ink(ctx, hexc("#6E5C4E"), lw=3.4)
    for lx in (-190, 160):
        ctx.rectangle(lx, 28, 30, 120)
        fill_ink(ctx, hexc("#54453B"), lw=3.0)
    ctx.rectangle(-130, -86, 260, 86)
    fill_ink(ctx, hexc("#7E8791"), lw=3.2)
    ellipse(ctx, 0, -140, 56, 56)
    fill_ink(ctx, hexc("#264A36"), lw=3.4)
    if active > 0.1:
        pulse = 1.0 + 0.08 * math.sin(t * 24)
        ellipse(ctx, 0, -140, 44 * pulse, 44 * pulse)
        fill_only(ctx, hexc("#56EB7C"), 0.85 * active)
    ctx.restore()


def draw_anvil_forge(ctx, s: float = 1.0, t: float = 0.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.move_to(-30, 56)
    ctx.line_to(130, 56)
    ctx.line_to(108, 16)
    ctx.line_to(160, -18)
    ctx.line_to(-52, -18)
    ctx.line_to(-18, 16)
    ctx.close_path()
    fill_ink(ctx, hexc("#525864"), lw=3.4)
    ctx.restore()


DOOM_PROPS = {
    "locket": lambda ctx: draw_locket(ctx, 1.45),
    "iron_mask_hot": lambda ctx: draw_hot_mask(ctx, 1.15),
    "iron_mask_held": lambda ctx: draw_iron_mask_held(ctx, 1.05),
    "wood_mask": lambda ctx: draw_wood_mask(ctx, 1.15),
    "family_photo": lambda ctx: draw_family_photo(ctx, 1.3),
    "green_cloak_folded": lambda ctx: draw_folded_cloak(ctx, 1.25),
    "iron_helmet": lambda ctx: draw_iron_helmet(ctx, 1.0),
}


# ---------------------------------------------------------------------------
# DR. DOOM (supports BOTH masked iron faceplate AND unmasked scarred Tony face!)
# ---------------------------------------------------------------------------
class DrDoom(Biped):
    name = "dr_doom"
    STEEL = hexc("#9DA6B0")
    STEEL_L = hexc("#C8D0D9")
    STEEL_D = hexc("#68727E")
    GREEN = hexc("#1F6E3E")
    GREEN_D = hexc("#134A29")
    GOLD = hexc("#E2B642")
    LEATHER = hexc("#6B4226")
    hip_y = -270.0
    sit_drop = 148.0
    shoulder = (90.0, -492.0)
    l_upper, l_fore = 104.0, 98.0
    arm_w = 40.0
    arm_col = STEEL
    neck = (0.0, -486.0)
    hand_r_px = 24.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=12.0, arm_l_el=-8.0, arm_r_sh=12.0, arm_r_el=-8.0,
            hand_l="fist", hand_r="fist", cloak_off=0.0, eye_glow=0.0, single_tear=0.0,
            mask_off=0.0, scar=1.0,
        ))
        self.exprs["menace"] = dict(self.exprs["determined"], brow=-0.9, lid=0.25, eye_glow=1.0)
        self.exprs["grief"] = dict(self.exprs["sad"], brow=0.9, lid=0.38, eye_glow=0.0)
        self.exprs["mask_tear"] = dict(self.exprs["sad"], brow=0.9, lid=0.35, single_tear=1.0, shine=0.9)
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=12, arm_l_el=-8, arm_r_sh=12, arm_r_el=-8,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          arm_l_back=False, arm_r_back=False, hand_l="fist", hand_r="fist",
                          head_tilt=0, head_dy=0, legs_hidden=False, cloak_off=0.0, eye_glow=0.0,
                          single_tear=0.0, mask_off=0.0)
        P["sit_throne"] = dict(P["stand"], sit=1.0, arm_l_tgt=(-110, -355), arm_r_tgt=(110, -355))
        P["cast_lightning"] = dict(P["stand"], lean=-4, arm_l_tgt=(-120, -390), arm_r_tgt=(195, -595),
                                   hand_r="open", head_tilt=-4, eye_glow=1.0)
        P["arms_crossed"] = dict(P["stand"], arm_l_tgt=(50, -400), arm_r_tgt=(-50, -400))
        P["crush_helmet"] = dict(P["stand"], lean=6, arm_l_sh=16, arm_l_el=-10, arm_r_sh=34, arm_r_el=56,
                                 prop_r="iron_helmet", eye_glow=1.0)
        P["unmask_hold"] = dict(P["stand"], arm_l_sh=14, arm_l_el=-10, arm_r_sh=42, arm_r_el=68,
                                prop_r="iron_mask_held", mask_off=1.0, head_tilt=-3)
        P["punch_wind"] = dict(P["stand"], lean=-10, arm_l_sh=20, arm_l_el=-12, arm_r_sh=110, arm_r_el=-45,
                               hand_r="fist", eye_glow=1.0)
        P["punch_mirror"] = dict(P["stand"], lean=14, arm_l_sh=20, arm_l_el=-12, arm_r_sh=68, arm_r_el=24,
                                 hand_r="fist", eye_glow=1.0)
        P["reach_glass"] = dict(P["stand"], lean=6, arm_l_sh=10, arm_l_el=-6, arm_r_sh=46, arm_r_el=62,
                                hand_r="open", head_tilt=4)
        P["drop_rain"] = dict(P["stand"], lean=6, arm_l_sh=8, arm_l_el=-4, arm_r_sh=8, arm_r_el=-4,
                              head_tilt=14, head_dy=8)
        P["kneel_photo"] = dict(P["stand"], sit=1.0, lean=6, arm_l_tgt=(-54, -395), arm_r_tgt=(54, -395),
                                prop_mid="family_photo", mask_off=1.0, head_tilt=8)
        P["kick_door"] = dict(P["stand"], lean=10, arm_l_sh=28, arm_l_el=-18, arm_r_sh=54, arm_r_el=58,
                              hand_r="open", eye_glow=1.0)
        P["shock_freeze"] = dict(P["stand"], lean=-4, arm_l_sh=26, arm_l_el=-12, arm_r_sh=26, arm_r_el=-12,
                                 hand_l="open", hand_r="open", eye_glow=0.0, head_tilt=8)
        P["kneel_give_toy"] = dict(P["stand"], sit=1.0, lean=-10, arm_l_sh=44, arm_l_el=46,
                                   arm_r_sh=-24, arm_r_el=-58, prop_l="wood_mask", prop_mid=None, head_tilt=-8)
        P["kneel_empty"] = dict(P["stand"], sit=1.0, lean=-4, arm_l_sh=14, arm_l_el=-10,
                                arm_r_sh=14, arm_r_el=-10, prop_mid=None, head_tilt=-6)
        P["walk_away"] = dict(P["stand"], lean=4, head_tilt=6)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            for side in (-1, 1):
                tube(ctx, [(side * 36, -135 + bob), (side * 64, -70 + bob), (side * 54, -14 + bob)], 38, self.STEEL)
                ellipse(ctx, side * 56, -12 + bob, 44, 18)
                fill_ink(ctx, self.STEEL_D)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 36, -264 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 124, hip[1] + d1[1] * 124)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 124, knee[1] + d2[1] * 124)
            tube(ctx, [hip, knee, ankle], 38, self.STEEL)
            ellipse(ctx, knee[0], knee[1], 24, 18)
            fill_ink(ctx, self.STEEL_L, lw=2.6)
            ellipse(ctx, ankle[0] + side * 12, ankle[1] + 4, 46, 18)
            fill_ink(ctx, self.STEEL_D)

    def draw_torso(self, ctx, st):
        if st.get("cloak_off", 0.0) < 0.5:
            sway = math.sin(st.get("t", 0.0) * 2.2) * 14.0
            cape_bot = -158 if st["sit"] > 0.5 else -30
            ctx.move_to(-92, -500)
            ctx.line_to(92, -500)
            ctx.curve_to(138, -340, 158 + sway, cape_bot - 90, 148 + sway, cape_bot)
            ctx.curve_to(50, cape_bot + 16, -50, cape_bot + 16, -148 + sway, cape_bot)
            ctx.curve_to(-158 + sway, cape_bot - 90, -138, -340, -92, -500)
            ctx.close_path()
            fill_ink(ctx, self.GREEN_D)
        ctx.rectangle(-28, -536, 56, 48)
        fill_ink(ctx, self.STEEL_D)
        for side in (-1, 1):
            ellipse(ctx, side * 86, -490, 28, 22)
            fill_ink(ctx, self.STEEL_L, lw=3.0)
        ctx.move_to(-86, -504)
        ctx.line_to(86, -504)
        ctx.line_to(72, -270)
        ctx.line_to(-72, -270)
        ctx.close_path()
        fill_ink(ctx, self.STEEL)
        ctx.move_to(-78, -500)
        ctx.line_to(78, -500)
        ctx.line_to(68, -280)
        ctx.line_to(84, -198)
        ctx.line_to(14, -198)
        ctx.line_to(0, -222)
        ctx.line_to(-14, -198)
        ctx.line_to(-84, -198)
        ctx.line_to(-68, -280)
        ctx.close_path()
        fill_ink(ctx, self.GREEN)
        ctx.rectangle(-72, -310, 144, 28)
        fill_ink(ctx, self.LEATHER, lw=3.0)
        ctx.rectangle(-20, -314, 40, 36)
        fill_ink(ctx, self.GOLD, lw=2.8)
        if st.get("cloak_off", 0.0) < 0.5:
            line(ctx, -46, -468, 46, -468, lw=4.0, col=self.GOLD)
            for sx in (-54, 54):
                ellipse(ctx, sx, -468, 17, 17)
                fill_ink(ctx, self.GOLD, lw=2.8)

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        ellipse(ctx, 0, 16, r, r * 1.05)
        fill_ink(ctx, self.STEEL_L)
        if shape == "open":
            for k in (-11, -3, 5, 13):
                line(ctx, k, 26, k, 40, lw=3.0)
        else:
            line(ctx, -12, 20, 12, 20, lw=2.6)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 20.0
        # hood framing head
        if st.get("cloak_off", 0.0) < 0.5:
            ctx.move_to(-86, -40)
            ctx.curve_to(-100, -145, -72, -236, 0, -248)
            ctx.curve_to(72, -236, 100, -145, 86, -40)
            ctx.curve_to(40, -16, -40, -16, -86, -40)
            ctx.close_path()
            fill_ink(ctx, self.GREEN)
            ellipse(ctx, 0, -120, 74, 96)
            fill_ink(ctx, self.GREEN_D, lw=2.4)
        else:
            ellipse(ctx, 0, -126, 68, 90)
            fill_ink(ctx, self.STEEL_D)

        # UNMASKED MODE: Tony Stark's scarred bearded face inside Doom's hood!
        if st.get("mask_off", 0.0) > 0.5:
            ctx.save()
            ctx.translate(0, -14)
            _draw_tony_face(ctx, st, fx, scar=st.get("scar", 1.0), glasses=False, in_hood=True)
            ctx.restore()
            return

        # MASKED MODE: riveted iron faceplate with expressive eyeholes
        ctx.move_to(fx - 54, -184)
        ctx.line_to(fx + 54, -184)
        ctx.line_to(fx + 62, -104)
        ctx.line_to(fx + 42, -32)
        ctx.line_to(fx - 42, -32)
        ctx.line_to(fx - 62, -104)
        ctx.close_path()
        fill_ink(ctx, self.STEEL)
        ctx.move_to(fx - 46, -176)
        ctx.line_to(fx + 46, -176)
        ctx.line_to(fx + 38, -148)
        ctx.line_to(fx - 38, -148)
        ctx.close_path()
        fill_only(ctx, self.STEEL_L, 0.7)
        ctx.move_to(fx - 10, -142)
        ctx.line_to(fx + 10, -142)
        ctx.line_to(fx + 14, -96)
        ctx.line_to(fx - 14, -96)
        ctx.close_path()
        fill_ink(ctx, self.STEEL_L, lw=2.4)
        for rx, ry in ((-46, -170), (46, -170), (-52, -104), (52, -104), (-34, -44), (34, -44)):
            ellipse(ctx, fx + rx, ry, 3.8, 3.8)
            fill_ink(ctx, self.STEEL_D, lw=1.6)
        ctx.move_to(fx - 36, -80)
        ctx.line_to(fx + 36, -80)
        ctx.line_to(fx + 28, -46)
        ctx.line_to(fx - 28, -46)
        ctx.close_path()
        fill_ink(ctx, self.STEEL_D, lw=2.8)
        for gx in (-22, -11, 0, 11, 22):
            line(ctx, fx + gx, -78, fx + gx * 0.85, -48, lw=2.8, col=INK)
        br = st["brow"]
        glow = st.get("eye_glow", 0.0)
        for side in (-1, 1):
            ex, ey = fx + side * 28, -124
            ctx.move_to(ex - side * 18, ey - 12 - 7 * br)
            ctx.line_to(ex + side * 20, ey - 14 + 8 * br)
            ctx.line_to(ex + side * 16, ey + 11)
            ctx.line_to(ex - side * 16, ey + 11)
            ctx.close_path()
            fill_ink(ctx, hexc("#1A171D"), lw=2.8)
            if st["eye_open"] > 0.15:
                if glow > 0.3:
                    ellipse(ctx, ex + st["pupil_x"] * 5, ey - 1 + st["pupil_y"] * 4, 11, 7)
                    fill_only(ctx, hexc("#66F58E"), min(1, glow))
                    ellipse(ctx, ex + st["pupil_x"] * 5, ey - 1 + st["pupil_y"] * 4, 5, 4)
                    fill_only(ctx, (1, 1, 1), 0.9)
                else:
                    ellipse(ctx, ex, ey, 12, 8 * st["eye_open"])
                    fill_only(ctx, hexc("#E8E6E0"))
                    ellipse(ctx, ex + st["pupil_x"] * 5, ey + st["pupil_y"] * 3, 5.0 * st["pupil_s"], 5.5 * st["pupil_s"])
                    fill_only(ctx, hexc("#2B2320"))
                    if st["shine"] > 0.1:
                        ellipse(ctx, ex - 2, ey - 2, 2.2, 2.5)
                        fill_only(ctx, (1, 1, 1), 0.95)
        stear = st.get("single_tear", 0.0)
        if stear > 0.02:
            ty = -112 + 82 * stear
            line(ctx, fx + 28, -112, fx + 28, ty - 12, lw=4.8, col=hexc("#9AD8F7"), alpha=0.85)
            teardrop(ctx, fx + 28, ty, 12.5, alpha=0.98)

    def draw_over_head(self, ctx, st):
        if st.get("cloak_off", 0.0) < 0.5:
            ctx.move_to(-86, -504)
            ctx.curve_to(-40, -478, 40, -478, 86, -504)
            ctx.line_to(94, -472)
            ctx.curve_to(40, -448, -40, -448, -94, -472)
            ctx.close_path()
            fill_ink(ctx, self.GREEN, lw=3.2)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# TONY / SCIENTIST VICTOR (shares EXACT same face as unmasked Dr. Doom!)
# ---------------------------------------------------------------------------
class TonyVictor(Biped):
    name = "tony_victor"
    SKIN = hexc("#F4CFAF")
    LAB_COAT = hexc("#FAF8F2")
    GREEN_SHIRT = hexc("#2B8A4E")
    TONY_RED = hexc("#C83432")
    TONY_DARK = hexc("#2C3240")
    PANTS = hexc("#3F4452")
    SHOE = hexc("#2B2420")
    hip_y = -265.0
    sit_drop = 150.0
    shoulder = (64.0, -482.0)
    l_upper, l_fore = 98.0, 92.0
    arm_w = 30.0
    arm_col = LAB_COAT
    neck = (0.0, -502.0)
    hand_r_px = 18.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
            hand_l="open", hand_r="open", outfit="lab", scar=0.0, glasses=1.0,
        ))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          head_tilt=0, head_dy=0, legs_hidden=False)
        P["open_arms"] = dict(P["stand"], arm_l_sh=54, arm_l_el=38, arm_r_sh=54, arm_r_el=38)
        P["hug_kid"] = dict(P["stand"], lean=6, arm_l_sh=20, arm_l_el=-44, arm_r_sh=46, arm_r_el=24)
        P["wave_happy"] = dict(P["stand"], arm_l_sh=12, arm_l_el=-6, arm_r_sh=140, arm_r_el=26)
        P["kneel_grief"] = dict(P["stand"], sit=1.0, lean=10, arm_l_tgt=(-44, -390), arm_r_tgt=(44, -390),
                                prop_mid="wood_mask", head_tilt=12)
        P["shock_blast"] = dict(P["stand"], lean=-10, arm_l_sh=125, arm_l_el=25, arm_r_sh=125, arm_r_el=25,
                                head_tilt=-8)

    _cur_arm = LAB_COAT

    def draw_arm_tube(self, ctx, S, E, W):
        tube(ctx, [S, E, W], self.arm_w, self._cur_arm)

    def draw_local(self, ctx, st):
        self._cur_arm = self.TONY_RED if st.get("outfit") == "tony" else self.LAB_COAT
        super().draw_local(ctx, st)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.5:
            for side in (-1, 1):
                tube(ctx, [(side * 28, -118 + bob), (side * 58, -56 + bob), (side * 46, -14 + bob)], 30, self.PANTS)
                ellipse(ctx, side * 52, -12 + bob, 38, 15)
                fill_ink(ctx, self.SHOE)
            return
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 28, -260 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            ankle = (hip[0] + d1[0] * 244, hip[1] + d1[1] * 244)
            tube(ctx, [hip, ankle], 28, self.PANTS)
            ellipse(ctx, ankle[0] + side * 12, ankle[1] + 4, 40, 16)
            fill_ink(ctx, self.SHOE)

    def draw_torso(self, ctx, st):
        ctx.rectangle(-16, -520, 32, 30)
        fill_ink(ctx, self.SKIN)
        if st.get("outfit") == "tony":
            # Tony Stark's cozy red-and-charcoal cabin jacket with tiny glowing blue arc reactor!
            ctx.move_to(-60, -496)
            ctx.line_to(60, -496)
            ctx.line_to(66, -264)
            ctx.line_to(-66, -264)
            ctx.close_path()
            fill_ink(ctx, self.TONY_RED)
            ctx.rectangle(-26, -496, 52, 232)
            fill_ink(ctx, self.TONY_DARK, lw=2.8)
            ellipse(ctx, 0, -412, 13, 13)
            fill_ink(ctx, hexc("#8AEBFF"), lw=2.2, ink=hexc("#2D7EA8"))
        else:
            # Scientist Victor in white lab coat over green shirt (foreshadowing Doom's green!)
            ctx.move_to(-56, -496)
            ctx.line_to(56, -496)
            ctx.line_to(66, -264)
            ctx.line_to(-66, -264)
            ctx.close_path()
            fill_ink(ctx, self.GREEN_SHIRT)
            for side in (-1, 1):
                ctx.move_to(side * 20, -496)
                ctx.line_to(side * 66, -496)
                ctx.line_to(side * 74, -206)
                ctx.line_to(side * 16, -206)
                ctx.close_path()
                fill_ink(ctx, self.LAB_COAT)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 14, self.hand_r_px, self.hand_r_px * 1.1)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        _draw_tony_face(ctx, st, turn * 18.0, scar=st.get("scar", 0.0),
                        glasses=bool(st.get("glasses", 0.0) > 0.5 and st.get("outfit") != "tony"),
                        in_hood=False)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# DOOM WIFE (warm loving wife in the lab flashback)
# ---------------------------------------------------------------------------
class DoomWife(Biped):
    name = "doom_wife"
    SKIN = hexc("#F8D8BE")
    HAIR = hexc("#7A3E28")
    DRESS = hexc("#DE5A5E")
    SHOE = hexc("#5E2D2C")
    hip_y = -245.0
    sit_drop = 140.0
    shoulder = (52.0, -448.0)
    l_upper, l_fore = 88.0, 82.0
    arm_w = 24.0
    arm_col = DRESS
    neck = (0.0, -468.0)
    hand_r_px = 15.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
                          arm_l_tgt=None, arm_r_tgt=None, head_tilt=0, head_dy=0)
        P["hands_heart"] = dict(P["stand"], arm_l_tgt=(-22, -380), arm_r_tgt=(22, -380))
        P["shock"] = dict(P["stand"], lean=-6, arm_l_sh=115, arm_l_el=25, arm_r_sh=115, arm_r_el=25)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        for side in (-1, 1):
            tube(ctx, [(side * 22, -170 + bob), (side * 22, -16 + bob)], 22, self.SKIN)
            ellipse(ctx, side * 26, -12 + bob, 32, 13)
            fill_ink(ctx, self.SHOE)

    def draw_torso(self, ctx, st):
        ctx.rectangle(-14, -482, 28, 28)
        fill_ink(ctx, self.SKIN)
        ctx.move_to(-46, -456)
        ctx.line_to(46, -456)
        ctx.line_to(82, -166)
        ctx.line_to(-82, -166)
        ctx.close_path()
        fill_ink(ctx, self.DRESS)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 12, self.hand_r_px, self.hand_r_px)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 16.0
        # long warm auburn hair behind head
        ellipse(ctx, turn * 4, -70, 78, 92)
        fill_ink(ctx, self.HAIR)
        ellipse(ctx, turn * 4, -88, 64, 72)
        fill_ink(ctx, self.SKIN)
        ctx.move_to(-66 + turn * 4, -86)
        ctx.curve_to(-72, -152, -34, -170, 0 + turn * 4, -170)
        ctx.curve_to(34, -170, 72, -152, 66 + turn * 4, -86)
        ctx.line_to(54 + turn * 4, -120)
        ctx.curve_to(24, -138, -24, -138, -54 + turn * 4, -120)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)
        for side in (-1, 1):
            cx, cy = fx + side * 24, -88
            if st["eyes"] == "happy":
                ctx.move_to(cx - 11, cy + 4)
                ctx.curve_to(cx - 4, cy - 9, cx + 4, cy - 9, cx + 11, cy + 4)
                stroke(ctx, lw=3.6)
            else:
                ellipse(ctx, cx, cy, 14, 18 * st["eye_open"])
                fill_ink(ctx, (1, 1, 1), lw=2.6)
                ellipse(ctx, cx + st["pupil_x"] * 5, cy + 2, 5.5, 6.8)
                fill_only(ctx, INK)
            br = st["brow"]
            line(ctx, cx - side * 12, cy - 23 - 5 * br, cx + side * 12, cy - 23 + 4 * br, lw=3.2, col=self.HAIR)
        y = -46
        if st["mouth"] in ("smile", "grin"):
            ctx.move_to(fx - 18, y - 4)
            ctx.curve_to(fx - 6, y + 10, fx + 6, y + 10, fx + 18, y - 4)
            stroke(ctx, lw=3.0)
        elif st["mouth"] == "o":
            ellipse(ctx, fx, y, 9, 12)
            fill_ink(ctx, hexc("#CC403A"), lw=2.6)
        else:
            ctx.move_to(fx - 16, y - 2)
            ctx.curve_to(fx - 5, y + 7, fx + 5, y + 7, fx + 16, y - 2)
            stroke(ctx, lw=3.0)
        blush(ctx, fx - 36, -64, 12, 6, 0.45 + st["blush"])
        blush(ctx, fx + 36, -64, 12, 6, 0.45 + st["blush"])

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# DOOM SON (adorable little boy holding/wearing the wooden toy mask!)
# ---------------------------------------------------------------------------
class DoomSon(Biped):
    name = "doom_son"
    SKIN = hexc("#F6D5B8")
    HAIR = hexc("#3A251B")
    SHIRT = hexc("#3BA85E")
    SHORTS = hexc("#4A5D7A")
    SHOE = hexc("#C84E44")
    hip_y = -132.0
    sit_drop = 75.0
    shoulder = (38.0, -256.0)
    l_upper, l_fore = 52.0, 48.0
    arm_w = 20.0
    arm_col = SHIRT
    neck = (0.0, -272.0)
    hand_r_px = 13.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=12.0, arm_l_el=-6.0, arm_r_sh=12.0, arm_r_el=-6.0, wear_mask=0.0))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=12, arm_l_el=-6, arm_r_sh=12, arm_r_el=-6,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          head_tilt=0, head_dy=0, wear_mask=0.0)
        P["cheer_mask"] = dict(P["stand"], arm_l_sh=130, arm_l_el=22, arm_r_sh=130, arm_r_el=22, wear_mask=1.0)
        P["hold_mask"] = dict(P["stand"], arm_l_sh=20, arm_l_el=-10, arm_r_sh=46, arm_r_el=52,
                              prop_r="wood_mask", wear_mask=0.0)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        for side in (-1, 1):
            tube(ctx, [(side * 16, -124 + bob), (side * 18, -14 + bob)], 18, self.SKIN)
            ellipse(ctx, side * 20, -12 + bob, 24, 11)
            fill_ink(ctx, self.SHOE)

    def draw_torso(self, ctx, st):
        ctx.rectangle(-38, -158, 76, 44)
        fill_ink(ctx, self.SHORTS)
        ctx.move_to(-38, -264)
        ctx.line_to(38, -264)
        ctx.line_to(42, -154)
        ctx.line_to(-42, -154)
        ctx.close_path()
        fill_ink(ctx, self.SHIRT)
        line(ctx, -38, -214, 38, -214, lw=8.0, col=hexc("#F6D64A"))

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 10, self.hand_r_px, self.hand_r_px)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 14.0
        ellipse(ctx, turn * 4, -64, 58, 58)
        fill_ink(ctx, self.SKIN)
        ctx.move_to(-60 + turn * 4, -60)
        ctx.curve_to(-66, -118, -32, -134, 0 + turn * 4, -134)
        ctx.curve_to(34, -134, 66, -116, 60 + turn * 4, -60)
        ctx.line_to(48 + turn * 4, -90)
        ctx.line_to(16 + fx, -104)
        ctx.line_to(-16 + fx, -96)
        ctx.line_to(-48 + turn * 4, -90)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)
        if st.get("wear_mask", 0.0) > 0.5:
            ctx.save()
            ctx.translate(fx, -60)
            draw_wood_mask(ctx, 1.15)
            ctx.restore()
            return
        for side in (-1, 1):
            cx, cy = fx + side * 20, -64
            ellipse(ctx, cx, cy, 13, 16)
            fill_ink(ctx, (1, 1, 1), lw=2.6)
            ellipse(ctx, cx + st["pupil_x"] * 5, cy + 2, 5.5, 6.5)
            fill_only(ctx, INK)
        ctx.move_to(fx - 18, -32)
        ctx.curve_to(fx - 6, -18, fx + 6, -18, fx + 18, -32)
        stroke(ctx, lw=3.0)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# YOUNG VICTOR (kept for reusability)
# ---------------------------------------------------------------------------
class YoungVictor(Biped):
    name = "young_victor"
    SKIN = hexc("#F4D3B6")
    HAIR = hexc("#282126")
    TUNIC = hexc("#9E7E5B")
    COAT = hexc("#6B4A32")
    PANTS = hexc("#463E3A")
    BOOT = hexc("#3A261B")
    hip_y = -215.0
    sit_drop = 135.0
    shoulder = (54.0, -396.0)
    l_upper, l_fore = 78.0, 74.0
    arm_w = 28.0
    arm_col = TUNIC
    neck = (0.0, -420.0)
    hand_r_px = 16.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
                                  coat=0.0, scar=0.0, mask_on=0.0))
        self.poses = {"stand": dict(sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6)}

    def draw_legs(self, ctx, st):
        for side in (-1, 1):
            tube(ctx, [(side * 24, -210), (side * 24, -14)], 24, self.PANTS)
            ellipse(ctx, side * 30, -12, 34, 15)
            fill_ink(ctx, self.BOOT)

    def draw_torso(self, ctx, st):
        ctx.rectangle(-52, -408, 104, 198)
        fill_ink(ctx, self.TUNIC)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 12, self.hand_r_px, self.hand_r_px)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        ellipse(ctx, 0, -84, 74, 82)
        fill_ink(ctx, self.SKIN)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# LATVERIA CHILD / MORGAN (supports winter dress OR Tony's daughter pink pajamas!)
# ---------------------------------------------------------------------------
class LatveriaChild(Biped):
    name = "latveria_child"
    SKIN = hexc("#F8D8C0")
    HAIR = hexc("#6E3E26")
    DRESS = hexc("#6D849B")
    PINK_DRESS = hexc("#F2A6C0")
    GREEN = hexc("#1F6E3E")
    GOLD = hexc("#E2B642")
    BOOT = hexc("#4A3326")
    hip_y = -138.0
    sit_drop = 80.0
    shoulder = (38.0, -264.0)
    l_upper, l_fore = 54.0, 50.0
    arm_w = 20.0
    arm_col = DRESS
    neck = (0.0, -280.0)
    hand_r_px = 13.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
                                  hand_l="open", hand_r="open", doom_cloak=0.0, outfit="winter"))
        P = self.poses
        P["stand"] = dict(sit=0.0, lean=0.0, arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
                          arm_l_tgt=None, arm_r_tgt=None, prop_l=None, prop_r=None, prop_mid=None,
                          head_tilt=0, head_dy=0, legs_hidden=False, doom_cloak=0.0)
        P["shiver"] = dict(P["stand"], lean=4, arm_l_tgt=(28, -214), arm_r_tgt=(-28, -214), head_tilt=6)
        P["flinch"] = dict(P["stand"], lean=-10, arm_l_tgt=(-44, -290), arm_r_tgt=(44, -290), head_tilt=-10)
        P["wrapped"] = dict(P["stand"], arm_l_tgt=(22, -214), arm_r_tgt=(-22, -214), head_tilt=-4, doom_cloak=1.0)
        P["run_hug"] = dict(P["stand"], lean=12, arm_l_sh=46, arm_l_el=40, arm_r_sh=54, arm_r_el=46, head_tilt=-6)
        P["hug_armor"] = dict(P["stand"], lean=8, arm_l_sh=20, arm_l_el=-20, arm_r_sh=48, arm_r_el=52, head_tilt=-14)
        P["hold_wood_mask"] = dict(P["stand"], arm_l_tgt=(-28, -214), arm_r_tgt=(28, -214),
                                   prop_mid="wood_mask", head_tilt=-6)

    _cur_arm = DRESS

    def draw_arm_tube(self, ctx, S, E, W):
        tube(ctx, [S, E, W], self.arm_w, self._cur_arm)

    def draw_local(self, ctx, st):
        self._cur_arm = self.PINK_DRESS if st.get("outfit") == "morgan" else self.DRESS
        super().draw_local(ctx, st)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        for side in (-1, 1):
            hip = (side * 18, -130 + bob)
            ankle = (side * 20, -14 + bob)
            tube(ctx, [hip, ankle], 18, hexc("#F8D8C0") if st.get("outfit") == "morgan" else hexc("#E4D8CC"))
            ellipse(ctx, ankle[0] + side * 6, ankle[1] + 2, 24, 11)
            fill_ink(ctx, hexc("#E86C94") if st.get("outfit") == "morgan" else self.BOOT)

    def draw_torso(self, ctx, st):
        col = self.PINK_DRESS if st.get("outfit") == "morgan" else self.DRESS
        ctx.move_to(-40, -274)
        ctx.line_to(40, -274)
        ctx.line_to(62, -110)
        ctx.line_to(-62, -110)
        ctx.close_path()
        fill_ink(ctx, col)
        if st.get("outfit") == "morgan":
            ellipse(ctx, 0, -210, 14, 14)
            fill_ink(ctx, hexc("#FFF4F7"), lw=2.0)
        if st.get("doom_cloak", 0.0) > 0.5:
            ctx.move_to(-52, -278)
            ctx.line_to(52, -278)
            ctx.curve_to(86, -210, 90, -104, 80, -44)
            ctx.curve_to(25, -30, -25, -30, -80, -44)
            ctx.curve_to(-90, -104, -86, -210, -52, -278)
            ctx.close_path()
            fill_ink(ctx, self.GREEN)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 10, self.hand_r_px, self.hand_r_px)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 14.0
        for side in (-1, 1):
            for k in range(3):
                ellipse(ctx, side * 56, -42 + k * 20, 12, 13)
                fill_ink(ctx, self.HAIR, lw=2.6)
            if st.get("outfit") == "morgan":
                ellipse(ctx, side * 52, -104, 12, 9, rot=side * 0.4)
                fill_ink(ctx, hexc("#E8648E"), lw=2.2)
        ellipse(ctx, turn * 4, -66, 62, 62)
        fill_ink(ctx, self.SKIN)
        ctx.move_to(-66 + turn * 4, -56)
        ctx.curve_to(-72, -120, -34, -138, 0 + turn * 4, -138)
        ctx.curve_to(34, -138, 72, -120, 66 + turn * 4, -56)
        ctx.line_to(52 + turn * 4, -88)
        ctx.curve_to(24, -104, -24, -104, -52 + turn * 4, -88)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)
        eo, shape = st["eye_open"], st["eyes"]
        for side in (-1, 1):
            cx, cy, rx, ry = fx + side * 22, -64, 14, 18
            if shape == "happy":
                ctx.move_to(cx - 11, cy + 4)
                ctx.curve_to(cx - 4, cy - 9, cx + 4, cy - 9, cx + 11, cy + 4)
                stroke(ctx, lw=3.4)
            elif eo < 0.15:
                line(ctx, cx - 10, cy + 4, cx + 10, cy + 4, lw=3.0)
            else:
                ellipse(ctx, cx, cy, rx, ry * eo)
                fill_ink(ctx, (1, 1, 1), lw=2.6)
                px = cx + st["pupil_x"] * 5 - side * 2
                py = cy + 2 + st["pupil_y"] * 5
                ellipse(ctx, px, py, 6.0 * st["pupil_s"], 7.5 * st["pupil_s"])
                fill_only(ctx, INK)
                ellipse(ctx, px - 2, py - 3, 2.5, 3.0)
                fill_only(ctx, (1, 1, 1), 0.9)
            br = st["brow"]
            line(ctx, cx - side * 10, cy - ry - 5 - 5 * br, cx + side * 10, cy - ry - 5 + 4 * br, lw=3.0)
        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "smile_closed"):
            m = "talk"
        y = -28
        if m in ("smile", "grin"):
            ctx.move_to(fx - 18, y - 4)
            ctx.curve_to(fx - 6, y + 1, fx + 6, y + 1, fx + 18, y - 4)
            ctx.curve_to(fx + 14, y + 14, fx - 14, y + 14, fx - 18, y - 4)
            ctx.close_path()
            fill_ink(ctx, hexc("#D84A4A"), lw=2.6)
        elif m == "smile_closed":
            ctx.move_to(fx - 14, y - 2)
            ctx.curve_to(fx - 4, y + 7, fx + 4, y + 7, fx + 14, y - 2)
            stroke(ctx, lw=2.8)
        elif m == "talk":
            ellipse(ctx, fx, y, 10, 4 + 9 * talk)
            fill_ink(ctx, hexc("#D84A4A"), lw=2.4)
        elif m == "o":
            ellipse(ctx, fx, y, 8, 10)
            fill_ink(ctx, hexc("#D84A4A"), lw=2.4)
        else:
            pts = [(fx - 14 + i * 3.5, y + (2.5 if i % 2 else -2.5)) for i in range(9)]
            smooth_path(ctx, pts)
            stroke(ctx, lw=2.6)
        blush(ctx, fx - 34, -42, 11, 6, st["blush"])
        blush(ctx, fx + 34, -42, 11, 6, st["blush"])

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)
