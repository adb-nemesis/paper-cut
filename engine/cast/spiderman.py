#!/usr/bin/env python3
"""
engine/cast/spiderman.py — Procedural clean-cel cast & props for Episode 012
("Why Spider-Man Never Stops Talking Mid-Fight").

Characters:
  - SpiderMan: classic red-and-blue clean-cel Spider-Man with BIG expressive white lenses
    (dynamic squint, widen, furrow, curved smiling lenses, blink, tears), mask_off=0..1 for
    unmasked young Peter Parker, and bruised=0..1 torn suit & scuff marks.
  - UncleBen: kindly silver-haired older uncle in warm tan trenchcoat + plaid collar
    (supports lie=1.0 collapsed peacefully in the rainy alley).
  - ScaredKid: adorable 7-year-old boy in bright yellow hoodie & sneakers, messy dark hair,
    big expressive eyes (crouch_ears, peek_curious, giggle_offer).
  - VillainBrute: towering menacing Rhino/monster-villain silhouette in dark purple/charcoal
    steel armor with glowing yellow eyes, forehead horn, and massive fists.

Props (auto-registered into toon_cast.PROPS on import):
  - crayon_drawing: crumpled notebook paper with a kid's red-and-blue crayon drawing of
    Spider-Man + tiny heart (1.4x hero prop scale).
  - web_burst: dynamic white cartoon spider-web splash.
"""
from __future__ import annotations

import math

from toon_cast import Biped, PROPS
from toon_rig import (INK, LW, blush, cairo, clamp, ellipse, fill_ink, fill_only, hexc, limb_dir,
                      line, mix, smooth_path, stroke, sweat_drop, tear_stream, tube)


# ---------------------------------------------------------------------------
# PROPS
# ---------------------------------------------------------------------------
def draw_crayon_drawing(ctx, s: float = 1.4):
    """Hero prop: crumpled white notebook paper with a kid's red-and-blue crayon stick-figure
    drawing of Spider-Man + tiny red heart!"""
    ctx.save()
    ctx.scale(s, s)
    paper = hexc("#FFFDF6")
    crease = hexc("#D8D0C2")
    rule_b = hexc("#98C4E8")
    margin_r = hexc("#E89090")
    red = hexc("#E5312D")
    blue = hexc("#2564CC")
    heart_r = hexc("#EF3B4F")

    # slightly crumpled irregular notebook page silhouette
    ctx.move_to(-44, -52)
    ctx.line_to(-14, -55)
    ctx.line_to(16, -51)
    ctx.line_to(45, -54)
    ctx.line_to(48, -16)
    ctx.line_to(44, 18)
    ctx.line_to(47, 53)
    ctx.line_to(12, 50)
    ctx.line_to(-18, 55)
    ctx.line_to(-46, 51)
    ctx.line_to(-43, 14)
    ctx.line_to(-47, -18)
    ctx.close_path()
    fill_ink(ctx, paper, lw=2.8)

    # faint notebook ruled lines & margin line
    for ry in (-34, -18, -2, 14, 30, 44):
        line(ctx, -40, ry, 41, ry, lw=1.1, col=rule_b, alpha=0.55)
    line(ctx, -31, -50, -31, 49, lw=1.2, col=margin_r, alpha=0.55)

    # subtle paper crumple creases
    line(ctx, -42, -16, -16, -6, lw=1.3, col=crease, alpha=0.75)
    line(ctx, 18, -48, 36, -24, lw=1.3, col=crease, alpha=0.75)
    line(ctx, -12, 32, 38, 16, lw=1.3, col=crease, alpha=0.75)

    # cute kid's crayon stick-figure Spider-Man
    # blue stick legs
    line(ctx, -4, 15, -18, 41, lw=4.2, col=blue)
    line(ctx, 4, 15, 19, 40, lw=4.2, col=blue)
    # tiny red crayon boots
    line(ctx, -18, 41, -24, 42, lw=4.4, col=red)
    line(ctx, 19, 40, 26, 41, lw=4.4, col=red)

    # red torso + tiny black crayon spider
    ctx.move_to(-11, -12)
    ctx.line_to(11, -12)
    ctx.line_to(9, 17)
    ctx.line_to(-9, 17)
    ctx.close_path()
    fill_ink(ctx, red, lw=2.0, ink=hexc("#A81D1C"))
    ellipse(ctx, 0, 2, 3.0, 3.8)
    fill_only(ctx, INK)
    for sy in (-1, 2, 5):
        line(ctx, -7, sy - 1, 7, sy + 1, lw=1.2, col=INK)

    # waving stick arms + cute crayon squiggle web
    line(ctx, -11, -8, -28, -22, lw=4.0, col=red)
    line(ctx, 11, -8, 29, -18, lw=4.0, col=red)
    ctx.move_to(29, -18)
    ctx.curve_to(35, -24, 34, -30, 40, -34)
    stroke(ctx, lw=1.8, col=hexc("#687488"))

    # big cute round red Spider-Man crayon head with white Spidey eyes!
    ellipse(ctx, 0, -27, 15, 16)
    fill_ink(ctx, red, lw=2.2, ink=hexc("#A81D1C"))
    for side in (-1, 1):
        ellipse(ctx, side * 6.0, -27.5, 4.8, 3.4, rot=-side * 0.35)
        fill_ink(ctx, (1, 1, 1), lw=1.8)

    # adorable red crayon HEART floating top-right!
    hx, hy = 25, -36
    ctx.move_to(hx, hy + 8)
    ctx.curve_to(hx - 12, hy, hx - 11, hy - 10, hx - 4, hy - 10)
    ctx.curve_to(hx - 1, hy - 10, hx, hy - 6, hx, hy - 5)
    ctx.curve_to(hx, hy - 6, hx + 1, hy - 10, hx + 4, hy - 10)
    ctx.curve_to(hx + 11, hy - 10, hx + 12, hy, hx, hy + 8)
    ctx.close_path()
    fill_ink(ctx, heart_r, lw=1.8, ink=hexc("#9C1B28"))
    ctx.restore()


def draw_web_burst(ctx, s: float = 1.25):
    """Dynamic white cartoon spider-web splash!"""
    ctx.save()
    ctx.scale(s, s)
    web_fill = hexc("#F4F9FF")
    web_ink = hexc("#2B3445")
    spokes = 8
    outer_r = 50.0
    pts_outer = []
    for i in range(spokes):
        a = i * (2 * math.pi / spokes) - math.pi / 2
        r = outer_r * (1.08 if i % 2 == 0 else 0.86)
        pts_outer.append((math.cos(a) * r, math.sin(a) * r))

    # scalloped translucent white web silhouette so it pops on ANY background!
    ctx.move_to(*pts_outer[0])
    for i in range(spokes):
        p1 = pts_outer[i]
        p2 = pts_outer[(i + 1) % spokes]
        mx, my = (p1[0] + p2[0]) * 0.36, (p1[1] + p2[1]) * 0.36
        ctx.curve_to(mx, my, mx, my, p2[0], p2[1])
    ctx.close_path()
    fill_ink(ctx, web_fill, lw=3.0, ink=web_ink, alpha=0.95)

    # concentric scalloped web rings
    for ring in (0.36, 0.68):
        for i in range(spokes):
            p1 = (pts_outer[i][0] * ring, pts_outer[i][1] * ring)
            p2 = (pts_outer[(i + 1) % spokes][0] * ring, pts_outer[(i + 1) % spokes][1] * ring)
            mx, my = (p1[0] + p2[0]) * 0.42, (p1[1] + p2[1]) * 0.42
            ctx.move_to(*p1)
            ctx.curve_to(mx, my, mx, my, p2[0], p2[1])
            stroke(ctx, lw=2.2, col=web_ink, alpha=0.85)

    # radial web spokes
    for px, py in pts_outer:
        line(ctx, 0, 0, px, py, lw=2.6, col=web_ink, alpha=0.9)
        line(ctx, 0, 0, px * 0.92, py * 0.92, lw=1.2, col=(1, 1, 1), alpha=0.95)

    # energetic splash droplets around edges
    for ang_deg, dist, rr in ((24, 60, 5.2), (112, 56, 4.4), (208, 61, 5.0), (305, 57, 4.2)):
        a = math.radians(ang_deg)
        ellipse(ctx, math.cos(a) * dist, math.sin(a) * dist, rr * 1.4, rr * 0.85, rot=a)
        fill_ink(ctx, (1, 1, 1), lw=2.2, ink=web_ink)

    ellipse(ctx, 0, 0, 10, 10)
    fill_ink(ctx, (1, 1, 1), lw=2.4, ink=web_ink)
    ctx.restore()


SPIDEY_PROPS = {
    "crayon_drawing": lambda ctx: draw_crayon_drawing(ctx, 1.4),
    "web_burst": lambda ctx: draw_web_burst(ctx, 1.25),
}

# Register props immediately into toon_cast.PROPS on import!
PROPS.update(SPIDEY_PROPS)


# ---------------------------------------------------------------------------
# shared helpers: seamless forearm/boot band & expressive human face
# ---------------------------------------------------------------------------
def _draw_segment_sleeve(ctx, p0, p1, width: float, fill, lw: float = LW, ink=INK):
    """Draw a clean straight-cut sleeve/glove/boot band from p0 (flat seam) to p1 (rounded cap),
    so there is ZERO bulbous rounded pill bump at the cuff!"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = max(1e-3, math.hypot(dx, dy))
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    hw = width * 0.5
    ang = math.atan2(dy, dx)
    ctx.new_path()
    ctx.move_to(p0[0] + nx * hw, p0[1] + ny * hw)
    ctx.line_to(p1[0] + nx * hw, p1[1] + ny * hw)
    ctx.arc_negative(p1[0], p1[1], hw, ang + math.pi / 2, ang - math.pi / 2)
    ctx.line_to(p0[0] - nx * hw, p0[1] - ny * hw)
    ctx.close_path()
    fill_ink(ctx, fill, lw=lw, ink=ink)


def _draw_human_eyes(ctx, st, fx: float, *, cy: float, sep: float, rx: float, ry: float,
                     skin, hair, iris=INK, brow_lw: float = 3.8, brow_gap: float = 7.0):
    eo = st["eye_open"]
    shape = st["eyes"]
    br = st["brow"]
    for side in (-1, 1):
        cx = fx + side * sep
        if shape == "happy":
            ctx.move_to(cx - rx * 0.82, cy + 4)
            ctx.curve_to(cx - rx * 0.28, cy - ry * 0.58, cx + rx * 0.28, cy - ry * 0.58, cx + rx * 0.82, cy + 4)
            stroke(ctx, lw=3.8)
        elif shape in ("sad_closed", "sleep"):
            ctx.move_to(cx - rx * 0.82, cy - 2)
            ctx.curve_to(cx - rx * 0.28, cy + ry * 0.48, cx + rx * 0.28, cy + ry * 0.48, cx + rx * 0.82, cy - 2)
            stroke(ctx, lw=3.6)
        elif eo < 0.14:
            line(ctx, cx - rx * 0.8, cy + 3, cx + rx * 0.8, cy + 3, lw=3.4)
        else:
            ery = ry * max(0.0, eo)
            if shape == "shock":
                ery = min(ry * 1.18, ery * 1.15)
            ecy = cy + (ry - ery) * 0.75
            ellipse(ctx, cx, ecy, rx, ery)
            fill_ink(ctx, (1, 1, 1), lw=2.8)
            ps = st["pupil_s"] * (1.0 + 0.22 * st["shine"])
            if shape == "shock":
                ps *= 0.68
            px = cx + st["pupil_x"] * rx * 0.42 - side * 1.8
            py = ecy + 1.8 + st["pupil_y"] * ery * 0.35
            ctx.save()
            ellipse(ctx, cx, ecy, max(1.0, rx - 1.5), max(1.0, ery - 1.5))
            ctx.clip()
            ellipse(ctx, px, py, rx * 0.42 * ps, ry * 0.42 * ps)
            fill_only(ctx, iris)
            sh_a = max(0.85, min(1.0, st["shine"] * 1.25)) if st["shine"] > 0.05 else 0.72
            ellipse(ctx, px - rx * 0.15 * ps, py - ry * 0.18 * ps, max(2.0, rx * 0.16 * ps), max(2.2, ry * 0.16 * ps))
            fill_only(ctx, (1, 1, 1), sh_a)
            if st["shine"] > 0.35:
                ellipse(ctx, px + rx * 0.14 * ps, py + ry * 0.16 * ps, rx * 0.09 * ps, ry * 0.09 * ps)
                fill_only(ctx, (1, 1, 1), min(1.0, st["shine"]))
            if st["lid"] > 0.02:
                iy = ecy - ery + ery * 2.0 * st["lid"] * (1.0 - 0.55 * br)
                oy = ecy - ery + ery * 2.0 * st["lid"] * (1.0 + 0.55 * br)
                ix, ox = cx - side * (rx + 2), cx + side * (rx + 2)
                ctx.move_to(ix, ecy - ery - 4)
                ctx.line_to(ix, iy)
                ctx.line_to(ox, oy)
                ctx.line_to(ox, ecy - ery - 4)
                ctx.close_path()
                fill_only(ctx, skin)
                line(ctx, ix, iy, ox, oy, lw=2.6)
            ctx.restore()
            ellipse(ctx, cx, ecy, rx, ery)
            stroke(ctx, lw=2.8)
        line(ctx, cx - side * (rx * 0.88), cy - ry - brow_gap - 7.0 * br,
             cx + side * (rx * 0.88), cy - ry - brow_gap + 6.0 * br, lw=brow_lw, col=hair)


def _draw_human_mouth(ctx, st, fx: float, y: float, scale: float = 1.0):
    m = st["mouth"]
    talk = st.get("talk", 0.0)
    if talk > 0.05 and m in ("neutral", "smile_closed", "frown", "wavy"):
        m = "talk"
    red, tongue = hexc("#D6443E"), hexc("#F2867C")
    s = scale
    if m in ("smile", "grin"):
        w = (24 if m == "grin" else 20) * s
        h = (20 if m == "grin" else 15) * s
        ctx.move_to(fx - w, y - 4 * s)
        ctx.curve_to(fx - 7 * s, y, fx + 7 * s, y, fx + w, y - 4 * s)
        ctx.curve_to(fx + w * 0.72, y + h, fx - w * 0.72, y + h, fx - w, y - 4 * s)
        ctx.close_path()
        fill_ink(ctx, red, lw=2.6)
        ellipse(ctx, fx, y + h * 0.56, w * 0.45, h * 0.28)
        fill_only(ctx, tongue)
    elif m == "smile_closed":
        ctx.move_to(fx - 17 * s, y - 3 * s)
        ctx.curve_to(fx - 5 * s, y + 7 * s, fx + 5 * s, y + 7 * s, fx + 17 * s, y - 3 * s)
        stroke(ctx, lw=3.0)
    elif m == "o":
        ellipse(ctx, fx, y + 1 * s, 9 * s, 12 * s)
        fill_ink(ctx, red, lw=2.6)
    elif m == "chomp":
        ellipse(ctx, fx, y + 1 * s, 15 * s, 11 * s)
        fill_ink(ctx, red, lw=2.6)
    elif m == "cry":
        w = 21 * s
        ctx.move_to(fx - w, y - 5 * s)
        ctx.line_to(fx + w, y - 5 * s)
        ctx.curve_to(fx + w * 0.78, y + 19 * s, fx - w * 0.78, y + 19 * s, fx - w, y - 5 * s)
        ctx.close_path()
        fill_ink(ctx, red, lw=2.8)
        ellipse(ctx, fx, y + 10 * s, w * 0.45, 5 * s)
        fill_only(ctx, tongue)
    elif m == "frown":
        ctx.move_to(fx - 16 * s, y + 6 * s)
        ctx.curve_to(fx - 5 * s, y - 5 * s, fx + 5 * s, y - 5 * s, fx + 16 * s, y + 6 * s)
        stroke(ctx, lw=3.0)
    elif m == "wavy":
        pts = [(fx - 18 * s + i * 4.5 * s, y + (3.2 * s if i % 2 else -3.2 * s)) for i in range(9)]
        smooth_path(ctx, pts)
        stroke(ctx, lw=2.8)
    elif m == "talk":
        ellipse(ctx, fx, y + 1 * s, 13 * s, (3.5 + 10.5 * talk) * s)
        fill_ink(ctx, red, lw=2.6)
    else:
        line(ctx, fx - 13 * s, y, fx + 13 * s, y, lw=3.0)


# ---------------------------------------------------------------------------
# 1. SPIDER-MAN (Masked with BIG expressive white lenses + unmasked Peter Parker!)
# ---------------------------------------------------------------------------
class SpiderMan(Biped):
    name = "spiderman"
    RED = hexc("#E4252D")
    RED_D = hexc("#B51A22")
    BLUE = hexc("#1E5BC6")
    BLUE_D = hexc("#154192")
    WHITE = (1.0, 1.0, 1.0)
    RIM = hexc("#151319")
    SKIN = hexc("#F6D4B8")
    HAIR = hexc("#5B3A24")
    BRUISE = hexc("#8F5B78")

    hip_y = -268.0
    sit_drop = 152.0
    shoulder = (66.0, -490.0)
    l_upper, l_fore = 98.0, 94.0
    arm_w = 30.0
    arm_col = BLUE
    neck = (0.0, -504.0)
    hand_r_px = 19.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=14.0, arm_l_el=-10.0, arm_r_sh=14.0, arm_r_el=-10.0,
            hand_l="open", hand_r="open",
            mask_off=0.0, bruised=0.0, kneel_style="hero",
        ))
        self.exprs["quip"] = dict(self.exprs["happy"], eyes="open", brow=-0.22, lid=0.22)
        self.exprs["warm_smile"] = dict(self.exprs["laugh"], eyes="happy", blush=0.15)
        self.exprs["hurt"] = dict(self.exprs["sad"], brow=0.85, lid=0.42, mouth="wavy", sweat=0.6)
        self.exprs["grief"] = dict(self.exprs["cry"], brow=0.95, lid=0.35, tears=0.9, sob=0.75, mouth="cry")

        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0, bob=0.0,
            arm_l_sh=14, arm_l_el=-10, arm_r_sh=14, arm_r_el=-10,
            arm_l_tgt=None, arm_r_tgt=None, arm_l_back=False, arm_r_back=False,
            hand_l="fist", hand_r="fist",
            leg_l_hip=8, leg_l_knee=0, leg_r_hip=8, leg_r_knee=0,
            prop_l=None, prop_r=None, prop_mid=None, prop_l_rot=0.0, prop_r_rot=0.0,
            head_tilt=0, head_dy=0, legs_hidden=False, kneel_style="hero",
        )
        # Classic THWIP wrist pose shooting web (compact, agile comic silhouette!)
        P["web_shoot"] = dict(
            P["stand"], lean=6,
            arm_l_sh=26, arm_l_el=-34, hand_l="fist",
            arm_r_sh=54, arm_r_el=36, hand_r="thwip",
            prop_r="web_burst",
            leg_l_hip=18, leg_l_knee=16, leg_r_hip=14, leg_r_knee=6,
            head_tilt=-5,
        )
        # Goofy hand-on-hip + pointing finger quip pose!
        P["joke_shrug"] = dict(
            P["stand"], lean=-4,
            arm_l_tgt=(-68, -310), hand_l="fist",
            arm_r_sh=46, arm_r_el=60, hand_r="point",
            head_tilt=-8,
        )
        # Slammed backward mid-air recoil!
        P["hit_recoil"] = dict(
            P["stand"], lean=-18, bob=-34,
            arm_l_sh=114, arm_l_el=-22, hand_l="open",
            arm_r_sh=108, arm_r_el=-18, hand_r="open",
            leg_l_hip=30, leg_l_knee=42, leg_r_hip=10, leg_r_knee=28,
            head_tilt=-14, head_dy=-4,
        )
        # Kneeling trembling on both knees, head bowed for Uncle Ben alley!
        P["kneel_grief"] = dict(
            P["stand"], sit=1.0, lean=12, kneel_style="both",
            arm_l_sh=18, arm_l_el=-32, hand_l="fist",
            arm_r_sh=18, arm_r_el=-32, hand_r="fist",
            head_tilt=16, head_dy=10,
        )
        # Hunched bruised hero walking slowly
        P["limp_tired"] = dict(
            P["stand"], lean=14,
            arm_l_tgt=(24, -360), hand_l="open",
            arm_r_sh=8, arm_r_el=-8, hand_r="open",
            leg_l_hip=14, leg_l_knee=18, leg_r_hip=-6, leg_r_knee=16,
            head_tilt=11, head_dy=7, bruised=1.0,
        )
        # Kneeling gently eye-level with a kid, compact goofy jazz-hand & knock-knock point!
        P["kneel_joke"] = dict(
            P["stand"], sit=1.0, lean=4, kneel_style="hero",
            arm_l_sh=28, arm_l_el=104, hand_l="jazz",
            arm_r_sh=34, arm_r_el=94, hand_r="point",
            head_tilt=-8,
        )
        # Holding crayon_drawing warmly by its left & right edges with both hands!
        P["hold_drawing"] = dict(
            P["stand"], sit=0.0, lean=2,
            arm_l_tgt=(-78, -365), hand_l="open",
            arm_r_tgt=(78, -365), hand_r="open",
            prop_mid="crayon_drawing",
            head_tilt=5,
        )

    def _draw_bruise_scuff(self, ctx, x: float, y: float, r: float = 13.0, alpha: float = 1.0):
        """Comic-book torn suit patch / dark scuff mark."""
        if alpha <= 0.05:
            return
        ctx.save()
        ctx.translate(x, y)
        ctx.move_to(-r, -r * 0.2)
        ctx.line_to(-r * 0.3, -r * 0.55)
        ctx.line_to(r * 0.2, -r * 0.25)
        ctx.line_to(r, -r * 0.45)
        ctx.line_to(r * 0.5, r * 0.4)
        ctx.line_to(-r * 0.2, r * 0.5)
        ctx.line_to(-r * 0.85, r * 0.25)
        ctx.close_path()
        fill_ink(ctx, mix(self.SKIN, self.BRUISE, 0.38), lw=2.0, alpha=alpha)
        for k in (-0.5, 0.0, 0.5):
            line(ctx, k * r - 4, r * 0.65, k * r + 5, r * 0.25, lw=1.8, col=INK, alpha=0.75 * alpha)
        ctx.restore()

    def draw_arm_tube(self, ctx, S, E, W):
        """Classic Spider-Man sleeve: seamless blue arm + clean straight-cut red forearm glove!"""
        # Full seamless blue arm base (zero kinks at elbow!)
        tube(ctx, [S, E, W], self.arm_w, self.BLUE)
        # Clean straight-cut red glove from 42% along forearm (E->W) to wrist W!
        cuff = (E[0] + (W[0] - E[0]) * 0.42, E[1] + (W[1] - E[1]) * 0.42)
        _draw_segment_sleeve(ctx, cuff, W, self.arm_w + 1.2, self.RED, lw=LW)

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        red = self.RED
        if shape == "thwip":
            # Iconic Spider-Man THWIP hand: index & pinky extended, middle/ring curled, thumb out!
            for fx_off, ang in ((-11, 0.28), (11, -0.28)):
                ctx.save()
                ctx.translate(fx_off, 16)
                ctx.rotate(ang)
                ctx.move_to(0, 0)
                ctx.line_to(0, 26)
                stroke(ctx, lw=10.5 + 2 * LW, col=INK)
                ctx.move_to(0, 0)
                ctx.line_to(0, 26)
                stroke(ctx, lw=10.5, col=red)
                ctx.restore()
            ctx.save()
            ctx.translate(-side * 14, 8)
            ctx.rotate(side * 0.95)
            ctx.move_to(0, 0)
            ctx.line_to(0, 20)
            stroke(ctx, lw=10.0 + 2 * LW, col=INK)
            ctx.move_to(0, 0)
            ctx.line_to(0, 20)
            stroke(ctx, lw=10.0, col=red)
            ctx.restore()
            ellipse(ctx, 0, 12, r * 0.95, r * 0.92)
            fill_ink(ctx, red, lw=3.2)
            for cx in (-4.5, 4.5):
                ellipse(ctx, cx, 16, 4.5, 6.2)
                fill_ink(ctx, self.RED_D, lw=2.2)
            return

        if shape == "point":
            ctx.save()
            ctx.translate(-side * 4, 16)
            ctx.move_to(0, 0)
            ctx.line_to(0, 27)
            stroke(ctx, lw=10.5 + 2 * LW, col=INK)
            ctx.move_to(0, 0)
            ctx.line_to(0, 27)
            stroke(ctx, lw=10.5, col=red)
            ctx.restore()
            ellipse(ctx, 0, 12, r * 0.92, r * 0.88)
            fill_ink(ctx, red, lw=3.2)
            line(ctx, -6, 15, 8, 15, lw=2.2)
            return

        if shape == "jazz":
            for ang in (-0.52, -0.2, 0.16, 0.5):
                ctx.save()
                ctx.translate(math.sin(ang) * 8, 15)
                ctx.rotate(-ang)
                ctx.move_to(0, 0)
                ctx.line_to(0, 22)
                stroke(ctx, lw=9.0 + 2 * LW, col=INK)
                ctx.move_to(0, 0)
                ctx.line_to(0, 22)
                stroke(ctx, lw=9.0, col=red)
                ctx.restore()
            ellipse(ctx, 0, 13, r * 0.95, r * 0.95)
            fill_ink(ctx, red, lw=3.2)
            return

        if shape == "fist":
            ellipse(ctx, 0, 13, r, r * 0.96)
            fill_ink(ctx, red, lw=3.2)
            line(ctx, -9, 16, 9, 16, lw=2.4)
            return

        ellipse(ctx, -side * 12, 9, 7, 11, rot=side * 0.55)
        fill_ink(ctx, red, lw=3.0)
        ellipse(ctx, 0, 16, r * 0.9, r * 1.12)
        fill_ink(ctx, red, lw=3.2)
        for k in (-1, 0, 1):
            line(ctx, k * 6, 26, k * 6, 33, lw=2.2)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        bruised = st.get("bruised", 0.0)
        if st["sit"] > 0.5:
            style = st.get("kneel_style", "hero")
            if style == "both":
                # Genuine kneeling on BOTH knees in grief: tucked red boots drawn behind thighs,
                # angled blue thighs fanning smoothly down to grounded knees!
                for side in (-1, 1):
                    knee = (side * 54, -22 + bob)
                    foot = (side * 90, -18 + bob)
                    # back tucked shin & boot sole behind thigh
                    tube(ctx, [knee, foot], 26, self.RED)
                    ellipse(ctx, foot[0] + side * 6, -15 + bob, 24, 15, rot=side * 0.25)
                    fill_ink(ctx, self.RED)
                for side in (-1, 1):
                    hip = (side * 24, -120 + bob)
                    knee = (side * 54, -22 + bob)
                    tube(ctx, [hip, knee], 33, self.BLUE)
                    # rounded knee cap resting on alley ground
                    ellipse(ctx, knee[0], -16 + bob, 20, 14)
                    fill_ink(ctx, self.BLUE, lw=3.0)
                    if bruised > 0.25 and side == 1:
                        self._draw_bruise_scuff(ctx, knee[0] - 2, knee[1] - 10, 11, bruised)
            else:
                # Friendly one-knee hero kneel (left knee on ground, right leg bent up with foot planted!)
                # Back kneeling leg (screen-left)
                hip_l = (-26, -120 + bob)
                knee_l = (-54, -20 + bob)
                foot_l = (-96, -18 + bob)
                tube(ctx, [knee_l, foot_l], 26, self.RED)
                ellipse(ctx, foot_l[0] - 8, -15 + bob, 24, 14, rot=-0.2)
                fill_ink(ctx, self.RED)
                tube(ctx, [hip_l, knee_l], 32, self.BLUE)
                # Front planted leg (screen-right)
                hip_r = (24, -120 + bob)
                knee_r = (76, -104 + bob)
                ankle_r = (70, -18 + bob)
                tube(ctx, [hip_r, knee_r, ankle_r], 31, self.BLUE)
                boot_top = (knee_r[0] + (ankle_r[0] - knee_r[0]) * 0.30,
                            knee_r[1] + (ankle_r[1] - knee_r[1]) * 0.30)
                _draw_segment_sleeve(ctx, boot_top, ankle_r, 32, self.RED, lw=LW)
                ellipse(ctx, ankle_r[0] + 16, -12 + bob, 38, 15)
                fill_ink(ctx, self.RED)
                if bruised > 0.25:
                    self._draw_bruise_scuff(ctx, knee_r[0] - 4, knee_r[1], 12, bruised)
            return

        # Standing / walking / recoiling legs
        # Seamless blue pelvis cap so hips never look detached even under strong lean!
        ellipse(ctx, 0, -264 + bob, 50, 22)
        fill_ink(ctx, self.BLUE, lw=3.0)
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 27, -262 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 122, hip[1] + d1[1] * 122)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 122, knee[1] + d2[1] * 122)
            tube(ctx, [hip, knee, ankle], 31, self.BLUE)
            boot_top = (knee[0] + d2[0] * 38, knee[1] + d2[1] * 38)
            _draw_segment_sleeve(ctx, boot_top, ankle, 32, self.RED, lw=LW)
            ellipse(ctx, ankle[0] + side * 12, ankle[1] + 4, 40, 15)
            fill_ink(ctx, self.RED)
            if bruised > 0.25 and side == 1:
                self._draw_bruise_scuff(ctx, knee[0], knee[1], 11, bruised)

    def draw_torso(self, ctx, st):
        bruised = st.get("bruised", 0.0)
        unmasked = st.get("mask_off", 0.0) > 0.5

        # Neck
        ctx.rectangle(-16, -526, 32, 34)
        fill_ink(ctx, self.SKIN if unmasked else self.RED)

        # Athletic tapered blue suit torso silhouette
        ctx.move_to(-66, -498)
        ctx.line_to(66, -498)
        ctx.line_to(54, -268)
        ctx.line_to(-54, -268)
        ctx.close_path()
        fill_ink(ctx, self.BLUE)

        # Classic red Spider-Man chest yoke + curved deltoid caps + V-waist belt!
        def _red_chest_path():
            ctx.move_to(-66, -498)
            ctx.line_to(66, -498)
            ctx.curve_to(78, -494, 78, -468, 64, -456)
            ctx.curve_to(44, -448, 34, -412, 30, -326)
            ctx.line_to(56, -320)
            ctx.line_to(54, -294)
            ctx.line_to(0, -270)
            ctx.line_to(-54, -294)
            ctx.line_to(-56, -320)
            ctx.line_to(-30, -326)
            ctx.curve_to(-34, -412, -44, -448, -64, -456)
            ctx.curve_to(-78, -468, -78, -494, -66, -498)
            ctx.close_path()

        _red_chest_path()
        fill_ink(ctx, self.RED, lw=3.2)

        # Subtle clean black web lines clipped strictly inside red chest!
        ctx.save()
        _red_chest_path()
        ctx.clip()
        line(ctx, 0, -500, 0, -270, lw=1.45, col=INK, alpha=0.58)
        for side in (-1, 1):
            ctx.move_to(side * 24, -500)
            ctx.curve_to(side * 22, -420, side * 16, -350, side * 18, -280)
            stroke(ctx, lw=1.4, col=INK, alpha=0.55)
        for wy in (-462, -416, -366, -310):
            ctx.move_to(-72, wy - 5)
            ctx.curve_to(-22, wy + 5, 22, wy + 5, 72, wy - 5)
            stroke(ctx, lw=1.4, col=INK, alpha=0.55)
        ctx.restore()

        _red_chest_path()
        stroke(ctx, lw=3.2, col=INK)

        # Iconic black SPIDER CHEST EMBLEM!
        sx, sy = 0.0, -408.0
        ellipse(ctx, sx, sy - 11, 6.2, 6.8)
        fill_only(ctx, self.RIM)
        ellipse(ctx, sx, sy + 5, 9.5, 13.0)
        fill_only(ctx, self.RIM)
        for side in (-1, 1):
            ctx.move_to(sx + side * 6, sy - 8)
            ctx.line_to(sx + side * 18, sy - 20)
            ctx.line_to(sx + side * 24, sy - 34)
            stroke(ctx, lw=3.0, col=self.RIM)
            ctx.move_to(sx + side * 8, sy - 3)
            ctx.line_to(sx + side * 24, sy - 10)
            ctx.line_to(sx + side * 30, sy - 18)
            stroke(ctx, lw=3.0, col=self.RIM)
            ctx.move_to(sx + side * 8, sy + 4)
            ctx.line_to(sx + side * 24, sy + 10)
            ctx.line_to(sx + side * 29, sy + 22)
            stroke(ctx, lw=3.0, col=self.RIM)
            ctx.move_to(sx + side * 6, sy + 11)
            ctx.line_to(sx + side * 17, sy + 22)
            ctx.line_to(sx + side * 21, sy + 36)
            stroke(ctx, lw=3.0, col=self.RIM)

        if unmasked:
            ctx.move_to(-32, -496)
            ctx.curve_to(-12, -482, 12, -482, 32, -496)
            ctx.line_to(36, -478)
            ctx.curve_to(12, -464, -12, -464, -36, -478)
            ctx.close_path()
            fill_ink(ctx, self.RED, lw=3.0)

        if bruised > 0.2:
            self._draw_bruise_scuff(ctx, -38, -458, 12, bruised)
            self._draw_bruise_scuff(ctx, 26, -356, 11, bruised)
            line(ctx, -18, -338, 8, -348, lw=2.2, col=INK, alpha=0.65 * bruised)

    def _draw_peter_face(self, ctx, st, fx: float, turn: float):
        """Unmasked young Peter Parker (for Uncle Ben alley flashback & emotional reveals)."""
        skin = self.SKIN
        hair = self.HAIR
        bruised = st.get("bruised", 0.0)
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 66 + turn * 5, -94, 13, 18)
            fill_ink(ctx, skin, lw=3.2)
        # youthful Peter Parker face
        ellipse(ctx, turn * 4, -100, 66, 78)
        fill_ink(ctx, skin)
        # fuller tousled warm-brown young Peter Parker hair!
        ctx.move_to(-72 + turn * 4, -92)
        ctx.curve_to(-84, -168, -46, -206, 0 + turn * 4, -204)
        ctx.curve_to(48, -206, 84, -168, 72 + turn * 4, -92)
        ctx.line_to(58 + turn * 4, -128)
        ctx.curve_to(44, -158, 20 + fx * 0.4, -160, 4 + fx * 0.5, -134)
        ctx.line_to(-4 + fx * 0.5, -154)
        ctx.curve_to(-20 + fx * 0.4, -158, -42, -150, -58 + turn * 4, -126)
        ctx.close_path()
        fill_ink(ctx, hair)
        # messy crown hair flick
        ctx.move_to(-14 + turn * 4, -198)
        ctx.curve_to(-2, -218, 16, -216, 26 + turn * 4, -198)
        stroke(ctx, lw=4.0, col=hair)

        if bruised > 0.2:
            ellipse(ctx, fx - 35, -80, 12, 6.5, rot=-0.2)
            fill_only(ctx, self.BRUISE, 0.55 * bruised)
            line(ctx, fx + 24, -142, fx + 38, -132, lw=2.4, col=hexc("#A83A3E"), alpha=0.85 * bruised)
            line(ctx, fx - 40, -83, fx - 28, -78, lw=2.0, col=hexc("#8A3038"), alpha=0.8 * bruised)

        _draw_human_eyes(ctx, st, fx, cy=-104, sep=24, rx=15, ry=19, skin=skin, hair=hair,
                         iris=hexc("#382820"), brow_lw=3.8, brow_gap=6.5)
        ctx.move_to(fx - 2, -90)
        ctx.curve_to(fx + 7, -82, fx + 7, -74, fx - 2, -72)
        stroke(ctx, lw=2.6)
        _draw_human_mouth(ctx, st, fx, -48, scale=0.98)
        blush(ctx, fx - 40, -76, 12, 6, st["blush"])
        blush(ctx, fx + 40, -76, 12, 6, st["blush"])
        # Tear streams positioned cleanly on outer cheeks so Peter's sobbing mouth stays crystal clear!
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 30, -84, -84 + 112 * st["tears"], 8.5, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.45))
        sweat_drop(ctx, 66, -148, 11, st["sweat"])

    def _draw_spidey_lens(self, ctx, side: int, cx: float, cy: float, st):
        """Draw ONE BIG ICONIC Spider-Man expressive white lens with thick black rim!"""
        shape = st["eyes"]
        eo = clamp(st["eye_open"], 0.0, 1.2)
        br = clamp(st["brow"], -1.0, 1.0)
        lid = clamp(st["lid"], 0.0, 0.85)
        px = st["pupil_x"] * 5.0
        py = st["pupil_y"] * 4.0

        ctx.save()
        ctx.translate(cx + px, cy + py)
        ctx.scale(side, 1.0)  # +x is OUTER cheek edge, -x is INNER nose bridge!

        # 1) HAPPY CURVED SMILING LENSES!! Big chunky bright white smiling arcs with thick black rim!
        if shape == "happy":
            # Outer thick black crescent smiling rim (generous height so white crescent gleams!)
            ctx.move_to(-24, 15)
            ctx.curve_to(-18, -32, 18, -36, 35, -6)
            ctx.curve_to(28, 10, 18, 16, 10, 8)
            ctx.curve_to(2, 0, -10, 4, -20, 19)
            ctx.close_path()
            fill_ink(ctx, self.RIM, lw=3.0, ink=self.RIM)
            # BIG BRIGHT WHITE SMILING CRESCENT INSIDE!
            ctx.move_to(-18, 10)
            ctx.curve_to(-12, -22, 14, -25, 27, -5)
            ctx.curve_to(21, 3, 14, 5, 8, -1)
            ctx.curve_to(0, -8, -9, -4, -18, 10)
            ctx.close_path()
            fill_only(ctx, self.WHITE)
            ctx.restore()
            return

        # 2) CLOSED / SLEEPING / WAILING LENSES
        if shape in ("sad_closed", "sleep") or eo < 0.14:
            y_in = -3 if shape == "sad_closed" else 2
            y_out = 9 if shape == "sad_closed" else 4
            ctx.move_to(-21, y_in)
            ctx.curve_to(-4, y_in + 11, 14, y_out + 7, 30, y_out)
            stroke(ctx, lw=8.5, col=self.RIM)
            ctx.move_to(-16, y_in + 1)
            ctx.curve_to(-3, y_in + 9, 12, y_out + 5, 25, y_out)
            stroke(ctx, lw=2.6, col=self.WHITE, alpha=0.9)
            ctx.restore()
            return

        # 3) OPEN / SQUINTING / WIDENED / FURROWED BIG EXPRESSIVE LENSES!
        wide = 1.24 if (shape == "shock" or st.get("pupil_s", 1.0) < 0.72) else 1.0
        sy = eo * wide

        in_top_y = (-8.0 - 10.0 * br + 18.0 * lid) * sy
        out_top_y = (-34.0 + 15.0 * br + 20.0 * lid) * sy
        mid_top_y = (-30.0 + 2.0 * br + 22.0 * lid) * sy
        bot_y = (27.0 * wide) * max(0.40, eo)
        in_top_y = min(in_top_y, bot_y - 12.0)
        out_top_y = min(out_top_y, bot_y - 12.0)
        mid_top_y = min(mid_top_y, bot_y - 14.0)

        w_in = -23.0 * (1.06 if wide > 1.1 else 1.0)
        w_out = 35.0 * (1.08 if wide > 1.1 else 1.0)

        def _lens_contour(inset: float):
            ix = w_in + inset * 0.85
            ox = w_out - inset * 0.92
            ity = in_top_y + inset * 0.92
            oty = out_top_y + inset * 1.12
            mty = mid_top_y + inset * 1.05
            by = bot_y - inset * 0.92
            if ity > by - 4.0:
                mid = (ity + by) * 0.5
                ity, by = mid - 2.0, mid + 2.0
            if oty > by - 4.0:
                oty = by - 4.0
            ctx.move_to(ix, ity)
            ctx.curve_to(ix + 14, mty, ox - 8, oty - 2, ox, oty)
            ctx.curve_to(ox + 3, by * 0.48, ox * 0.45, by, 2.5, by)
            ctx.curve_to(ix * 0.72, by * 0.95, ix - 3, (ity + by) * 0.52, ix, ity)
            ctx.close_path()

        # Outer thick iconic black rim
        _lens_contour(0.0)
        fill_ink(ctx, self.RIM, lw=3.0, ink=self.RIM)
        # Huge crisp bright white inner lens!
        _lens_contour(5.8)
        fill_only(ctx, self.WHITE)

        if st.get("shine", 0.0) > 0.15:
            ellipse(ctx, 6, (mid_top_y + bot_y) * 0.36, 7.0, 4.8, rot=-0.35)
            fill_only(ctx, hexc("#D8F0FF"), min(0.9, st["shine"]))
        ctx.restore()

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 18.0

        if st.get("mask_off", 0.0) > 0.5:
            self._draw_peter_face(ctx, st, fx, turn)
            return

        bruised = st.get("bruised", 0.0)

        def _mask_shape():
            # Bold classic Spider-Man mask oval with sleek tapered chin
            ctx.move_to(turn * 4, -190)
            ctx.curve_to(58 + turn * 4, -190, 74 + turn * 4, -148, 70 + turn * 4, -96)
            ctx.curve_to(65 + turn * 4, -46, 36 + turn * 4, -20, turn * 4, -18)
            ctx.curve_to(-36 + turn * 4, -20, -65 + turn * 4, -46, -70 + turn * 4, -96)
            ctx.curve_to(-74 + turn * 4, -148, -58 + turn * 4, -190, turn * 4, -190)
            ctx.close_path()

        _mask_shape()
        fill_ink(ctx, self.RED, lw=LW)

        # Perfectly symmetrical, clean, uncluttered mask web lines clipped strictly inside mask!
        ctx.save()
        _mask_shape()
        ctx.clip()
        ox, oy = fx, -104.0
        spoke_angles = (-90, -52, -14, 24, 58, 90, 122, 156, 194, 232)
        spoke_pts = []
        for deg in spoke_angles:
            a = math.radians(deg)
            spoke_pts.append((math.cos(a), math.sin(a)))
            line(ctx, ox, oy, ox + math.cos(a) * 145, oy + math.sin(a) * 145, lw=1.45, col=INK, alpha=0.58)
        for r in (36.0, 64.0, 94.0):
            n = len(spoke_pts)
            for i in range(n):
                dx1, dy1 = spoke_pts[i]
                dx2, dy2 = spoke_pts[(i + 1) % n]
                p1 = (ox + dx1 * r, oy + dy1 * r)
                p2 = (ox + dx2 * r, oy + dy2 * r)
                mx = ox + (dx1 + dx2) * 0.5 * r * 0.85
                my = oy + (dy1 + dy2) * 0.5 * r * 0.85
                ctx.move_to(*p1)
                ctx.curve_to(mx, my, mx, my, p2[0], p2[1])
                stroke(ctx, lw=1.35, col=INK, alpha=0.56)

        if bruised > 0.25:
            self._draw_bruise_scuff(ctx, fx - 38, -56, 11, bruised)
            line(ctx, fx + 20, -166, fx + 38, -154, lw=2.2, col=INK, alpha=0.75 * bruised)
        ctx.restore()

        _mask_shape()
        stroke(ctx, lw=LW, col=INK)

        # BIG ICONIC EXPRESSIVE WHITE LENSES drawn crisply ON TOP of webs!
        for side in (-1, 1):
            lx = fx + side * 28.0
            ly = -108.0
            self._draw_spidey_lens(ctx, side, lx, ly, st)

        blush(ctx, fx - 40, -70, 11, 5, st["blush"] * 0.75)
        blush(ctx, fx + 40, -70, 11, 5, st["blush"] * 0.75)
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 28, -80, -80 + 95 * st["tears"], 9, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.4))
        sweat_drop(ctx, 68, -154, 11, st["sweat"])

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# 2. UNCLE BEN (Kindly silver-haired uncle in warm tan trenchcoat + plaid collar)
# ---------------------------------------------------------------------------
class UncleBen(Biped):
    name = "uncle_ben"
    SKIN = hexc("#F2CEB0")
    HAIR = hexc("#DCE0E6")
    HAIR_D = hexc("#858C98")
    COAT = hexc("#C8A26E")
    COAT_D = hexc("#A27C4A")
    PLAID = hexc("#9E383C")
    PLAID_L = hexc("#E8C496")
    PANTS = hexc("#4A4750")
    SHOE = hexc("#3B2920")

    hip_y = -265.0
    sit_drop = 148.0
    shoulder = (68.0, -482.0)
    l_upper, l_fore = 96.0, 92.0
    arm_w = 33.0
    arm_col = COAT
    neck = (0.0, -500.0)
    hand_r_px = 18.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=10.0, arm_l_el=-6.0, arm_r_sh=10.0, arm_r_el=-6.0,
            hand_l="open", hand_r="open", glasses=0.0,
        ))
        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0, lie=0.0, bob=0.0,
            arm_l_sh=10, arm_l_el=-6, arm_r_sh=10, arm_r_el=-6,
            arm_l_tgt=None, arm_r_tgt=None, arm_l_back=False, arm_r_back=False,
            hand_l="open", hand_r="open",
            prop_l=None, prop_r=None, prop_mid=None,
            head_tilt=0, head_dy=0, legs_hidden=False,
        )
        P["lie_alley"] = dict(
            P["stand"], lie=1.0, eyes="sleep", mouth="neutral",
        )

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 28, -258 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            ankle = (hip[0] + d1[0] * 242, hip[1] + d1[1] * 242)
            tube(ctx, [hip, ankle], 30, self.PANTS)
            ellipse(ctx, ankle[0] + side * 12, ankle[1] + 4, 40, 15)
            fill_ink(ctx, self.SHOE)

    def draw_torso(self, ctx, st):
        ctx.rectangle(-16, -518, 32, 32)
        fill_ink(ctx, self.SKIN)

        # Warm plaid shirt V-panel visible at collar!
        ctx.move_to(-32, -496)
        ctx.line_to(32, -496)
        ctx.line_to(26, -395)
        ctx.line_to(-26, -395)
        ctx.close_path()
        fill_ink(ctx, self.PLAID, lw=2.8)
        ctx.save()
        ctx.move_to(-30, -494)
        ctx.line_to(30, -494)
        ctx.line_to(24, -397)
        ctx.line_to(-24, -397)
        ctx.close_path()
        ctx.clip()
        for px in (-18, 0, 18):
            line(ctx, px, -496, px, -395, lw=2.6, col=self.PLAID_L, alpha=0.8)
        for py in (-474, -448, -422):
            line(ctx, -34, py, 34, py, lw=2.6, col=self.PLAID_L, alpha=0.8)
            line(ctx, -34, py + 11, 34, py + 11, lw=2.0, col=hexc("#2B3856"), alpha=0.7)
        ctx.restore()

        # Classic warm tan trenchcoat body
        ctx.move_to(-66, -492)
        ctx.line_to(-24, -492)
        ctx.line_to(0, -412)
        ctx.line_to(24, -492)
        ctx.line_to(66, -492)
        ctx.line_to(82, -172)
        ctx.line_to(-82, -172)
        ctx.close_path()
        fill_ink(ctx, self.COAT)

        for side in (-1, 1):
            ctx.move_to(side * 24, -492)
            ctx.line_to(side * 54, -482)
            ctx.line_to(side * 44, -446)
            ctx.line_to(side * 52, -432)
            ctx.line_to(0, -408)
            ctx.close_path()
            fill_ink(ctx, self.COAT_D, lw=2.8)

        line(ctx, 0, -408, 0, -172, lw=2.8, col=INK)
        for by in (-374, -338, -264):
            for side in (-1, 1):
                ellipse(ctx, side * 16, by, 5.0, 5.0)
                fill_ink(ctx, hexc("#5B4028"), lw=1.8)

        ctx.rectangle(-74, -312, 148, 22)
        fill_ink(ctx, self.COAT_D, lw=2.8)
        ctx.rectangle(-14, -316, 28, 30)
        fill_ink(ctx, hexc("#D4A84E"), lw=2.4)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 14, self.hand_r_px, self.hand_r_px * 1.05)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 16.0
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 68 + turn * 5, -96, 14, 19)
            fill_ink(ctx, self.SKIN)
        ellipse(ctx, turn * 4, -104, 68, 82)
        fill_ink(ctx, self.SKIN)
        ctx.move_to(-70 + turn * 4, -104)
        ctx.curve_to(-76, -174, -42, -200, 0 + turn * 4, -198)
        ctx.curve_to(44, -200, 76, -172, 70 + turn * 4, -104)
        ctx.line_to(58 + turn * 4, -138)
        ctx.curve_to(40, -166, 12 + fx * 0.4, -164, -8 + fx * 0.4, -156)
        ctx.curve_to(-32, -168, -50, -156, -58 + turn * 4, -134)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)
        ctx.move_to(-22 + turn * 4, -186)
        ctx.curve_to(8, -176, 36, -168, 52 + turn * 4, -148)
        stroke(ctx, lw=2.2, col=self.HAIR_D)

        for side in (-1, 1):
            line(ctx, fx + side * 44, -110, fx + side * 52, -114, lw=1.8, col=hexc("#B88E6E"), alpha=0.75)
            line(ctx, fx + side * 44, -104, fx + side * 52, -102, lw=1.8, col=hexc("#B88E6E"), alpha=0.75)

        _draw_human_eyes(ctx, st, fx, cy=-108, sep=25, rx=15, ry=18, skin=self.SKIN,
                         hair=self.HAIR_D, iris=hexc("#38302C"), brow_lw=4.0, brow_gap=7.0)
        if st.get("glasses", 0.0) > 0.5:
            for side in (-1, 1):
                ellipse(ctx, fx + side * 25, -108, 20, 20)
                stroke(ctx, lw=2.4, col=hexc("#6A5848"))
            line(ctx, fx - 5, -108, fx + 5, -108, lw=2.4, col=hexc("#6A5848"))

        ctx.move_to(fx - 3, -94)
        ctx.curve_to(fx + 9, -86, fx + 9, -74, fx - 2, -72)
        stroke(ctx, lw=2.8)
        _draw_human_mouth(ctx, st, fx, -46, scale=0.95)
        blush(ctx, fx - 40, -78, 12, 6, st["blush"])
        blush(ctx, fx + 40, -78, 12, 6, st["blush"])
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 25, -88, -88 + 115 * st["tears"], 11, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.4))

    def draw_lying(self, ctx, st):
        """Lying collapsed / peacefully on the wet alley cobblestones (origin = ground center)."""
        ctx.save()
        ellipse(ctx, 10, -6, 265, 32)
        fill_only(ctx, hexc("#141828"), 0.42)

        tube(ctx, [(96, -42), (218, -26)], 32, self.PANTS)
        tube(ctx, [(88, -22), (205, -14)], 32, self.PANTS)
        ellipse(ctx, 232, -26, 22, 36, rot=0.18)
        fill_ink(ctx, self.SHOE)
        ellipse(ctx, 218, -14, 22, 36, rot=0.25)
        fill_ink(ctx, self.SHOE)

        # warm tan trenchcoat draped horizontally
        ctx.move_to(-126, -78)
        ctx.curve_to(-50, -104, 65, -96, 134, -64)
        ctx.line_to(138, -14)
        ctx.curve_to(50, 2, -65, 2, -134, -18)
        ctx.close_path()
        fill_ink(ctx, self.COAT)

        ctx.rectangle(26, -86, 22, 82)
        fill_ink(ctx, self.COAT_D, lw=2.6)
        ctx.rectangle(22, -52, 30, 24)
        fill_ink(ctx, hexc("#D4A84E"), lw=2.2)

        # neck + plaid collar seamless bridge
        ctx.rectangle(-150, -64, 26, 28)
        fill_ink(ctx, self.SKIN, lw=2.4)
        ctx.move_to(-134, -66)
        ctx.line_to(-92, -78)
        ctx.line_to(-96, -24)
        ctx.line_to(-134, -34)
        ctx.close_path()
        fill_ink(ctx, self.PLAID, lw=2.6)
        line(ctx, -124, -68, -124, -32, lw=2.4, col=self.PLAID_L)
        line(ctx, -108, -74, -108, -28, lw=2.4, col=self.PLAID_L)
        line(ctx, -132, -50, -94, -50, lw=2.4, col=self.PLAID_L)

        # draped trenchcoat sleeve & open hand resting gently on ground
        tube(ctx, [(-82, -74), (-34, -34), (16, -22)], 30, self.COAT)
        ellipse(ctx, 28, -20, 18, 15)
        fill_ink(ctx, self.SKIN)

        # kindly silver-haired head resting peacefully on the left
        ctx.save()
        ctx.translate(-122, -50)
        ctx.rotate(math.radians(-82))
        ctx.scale(0.92, 0.92)
        hs = dict(st, head_turn=0.0)
        self.draw_head(ctx, hs)
        ctx.restore()
        ctx.restore()


# ---------------------------------------------------------------------------
# 3. SCARED KID (Adorable 7yo boy in bright yellow hoodie & sneakers!)
# ---------------------------------------------------------------------------
class ScaredKid(Biped):
    name = "scared_kid"
    SKIN = hexc("#F8D7BA")
    HAIR = hexc("#2B2326")
    HOODIE = hexc("#F5C832")
    HOODIE_D = hexc("#D6A018")
    JEANS = hexc("#3A5B92")
    SNEAKER = hexc("#E2443E")
    WHITE = (1.0, 1.0, 1.0)

    hip_y = -156.0
    sit_drop = 86.0
    shoulder = (44.0, -300.0)
    l_upper, l_fore = 64.0, 60.0
    arm_w = 23.0
    arm_col = HOODIE
    neck = (0.0, -316.0)
    hand_r_px = 14.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=12.0, arm_l_el=-6.0, arm_r_sh=12.0, arm_r_el=-6.0,
            hand_l="open", hand_r="open",
        ))
        self.exprs["terrified"] = dict(self.exprs["cry"], eyes="sad_closed", mouth="wavy", brow=1.0,
                                       tears=0.45, sob=0.85, sweat=1.0)
        self.exprs["hopeful"] = dict(self.exprs["surprised"], mouth="smile_closed", brow=0.4,
                                     pupil_s=1.2, shine=1.0, tears=0.2)
        self.exprs["giggle_tears"] = dict(self.exprs["laugh"], eyes="happy", mouth="grin",
                                          tears=0.38, blush=0.65, shine=0.9)

        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=0.0, bob=0.0,
            arm_l_sh=12, arm_l_el=-6, arm_r_sh=12, arm_r_el=-6,
            arm_l_tgt=None, arm_r_tgt=None, arm_l_back=False, arm_r_back=False,
            hand_l="open", hand_r="open",
            prop_l=None, prop_r=None, prop_mid=None,
            head_tilt=0, head_dy=0, legs_hidden=False,
        )
        # Crouching trembling with BOTH hands clamped squarely over his ears!!
        P["crouch_ears"] = dict(
            P["stand"], sit=1.0, lean=4,
            arm_l_tgt=(-64, -384), hand_l="open",
            arm_r_tgt=(64, -384), hand_r="open",
            head_tilt=3, head_dy=10,
        )
        # Peeking up curiously & hopefully
        P["peek_curious"] = dict(
            P["stand"], sit=0.72, lean=6,
            arm_l_tgt=(-44, -222), hand_l="open",
            arm_r_tgt=(44, -222), hand_r="open",
            head_tilt=-10, head_dy=0,
        )
        # Giggling through tears holding crayon_drawing cleanly by BOTH edges!
        P["giggle_offer"] = dict(
            P["stand"], sit=0.0, lean=5,
            arm_l_tgt=(-74, -252), hand_l="open",
            arm_r_tgt=(74, -252), hand_r="open",
            prop_mid="crayon_drawing",
            head_tilt=-6,
        )

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        if st["sit"] > 0.45:
            drop = st["sit"] * self.sit_drop
            hy = -152 + drop + bob
            for side in (-1, 1):
                knee = (side * 46, hy - 14)
                ankle = (side * 28, -14 + bob)
                tube(ctx, [(side * 18, hy), knee, ankle], 22, self.JEANS)
                ellipse(ctx, ankle[0] + side * 8, -11 + bob, 28, 12)
                fill_ink(ctx, self.SNEAKER)
                line(ctx, ankle[0] + side * 8 - 22, -4 + bob, ankle[0] + side * 8 + 22, -4 + bob, lw=4.5, col=self.WHITE)
            return

        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 20, -150 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            ankle = (hip[0] + d1[0] * 136, hip[1] + d1[1] * 136)
            tube(ctx, [hip, ankle], 22, self.JEANS)
            ellipse(ctx, ankle[0] + side * 9, ankle[1] + 2, 29, 13)
            fill_ink(ctx, self.SNEAKER)
            ellipse(ctx, ankle[0] + side * 24, ankle[1] + 3, 9, 8)
            fill_ink(ctx, self.WHITE, lw=2.2)
            line(ctx, ankle[0] + side * 9 - 22, ankle[1] + 10, ankle[0] + side * 9 + 22, ankle[1] + 10, lw=4.2, col=self.WHITE)

    def draw_torso(self, ctx, st):
        ctx.rectangle(-12, -328, 24, 24)
        fill_ink(ctx, self.SKIN)
        ellipse(ctx, 0, -296, 52, 22)
        fill_ink(ctx, self.HOODIE_D, lw=3.0)

        ctx.move_to(-44, -306)
        ctx.curve_to(-52, -260, -54, -200, -50, -148)
        ctx.curve_to(-20, -142, 20, -142, 50, -148)
        ctx.curve_to(54, -200, 52, -260, 44, -306)
        ctx.close_path()
        fill_ink(ctx, self.HOODIE)

        ctx.rectangle(-49, -162, 98, 16)
        fill_ink(ctx, self.HOODIE_D, lw=2.6)

        ctx.move_to(-28, -214)
        ctx.line_to(28, -214)
        ctx.line_to(34, -170)
        ctx.line_to(-34, -170)
        ctx.close_path()
        fill_ink(ctx, self.HOODIE_D, lw=2.6)

        for side in (-1, 1):
            ctx.move_to(side * 12, -298)
            ctx.curve_to(side * 14, -276, side * 12, -264, side * 15, -252)
            stroke(ctx, lw=3.2, col=self.WHITE)
            ellipse(ctx, side * 15, -250, 3.2, 3.2)
            fill_ink(ctx, self.WHITE, lw=1.6)

    def draw_hand(self, ctx, shape, side, st):
        ellipse(ctx, 0, 11, self.hand_r_px, self.hand_r_px * 1.05)
        fill_ink(ctx, self.SKIN)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 15.0
        for side in (-1, 1):
            if turn * side < -0.55:
                continue
            ellipse(ctx, side * 66 + turn * 4, -70, 13, 15)
            fill_ink(ctx, self.SKIN, lw=3.0)
        ellipse(ctx, turn * 4, -74, 66, 66)
        fill_ink(ctx, self.SKIN)

        ctx.move_to(-70 + turn * 4, -68)
        ctx.curve_to(-78, -134, -44, -156, -8 + turn * 4, -154)
        ctx.line_to(-18 + turn * 4, -172)
        ctx.line_to(6 + turn * 4, -156)
        ctx.line_to(18 + turn * 4, -174)
        ctx.line_to(30 + turn * 4, -152)
        ctx.curve_to(60, -148, 76, -118, 70 + turn * 4, -68)
        ctx.line_to(56 + turn * 4, -96)
        ctx.line_to(30 + fx * 0.6, -116)
        ctx.line_to(14 + fx * 0.6, -104)
        ctx.line_to(-4 + fx * 0.6, -118)
        ctx.line_to(-26 + fx * 0.6, -106)
        ctx.line_to(-56 + turn * 4, -96)
        ctx.close_path()
        fill_ink(ctx, self.HAIR)

        _draw_human_eyes(ctx, st, fx, cy=-72, sep=23, rx=16, ry=20, skin=self.SKIN,
                         hair=self.HAIR, iris=hexc("#2B2122"), brow_lw=3.4, brow_gap=5.5)
        ellipse(ctx, fx, -50, 3.6, 2.5)
        fill_only(ctx, hexc("#D69E7A"))
        _draw_human_mouth(ctx, st, fx, -30, scale=0.88)
        blush(ctx, fx - 38, -48, 12, 6, 0.25 + st["blush"] * 0.85)
        blush(ctx, fx + 38, -48, 12, 6, 0.25 + st["blush"] * 0.85)
        if st["tears"] > 0.01:
            for side in (-1, 1):
                tear_stream(ctx, fx + side * 27, -54, -54 + 78 * st["tears"], 8.0, st.get("t", 0),
                            alpha=min(1.0, st["tears"] * 1.45))
        sweat_drop(ctx, 64, -118, 10, st["sweat"])

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


# ---------------------------------------------------------------------------
# 4. VILLAIN BRUTE (Towering armored Rhino/monster antagonist!)
# ---------------------------------------------------------------------------
class VillainBrute(Biped):
    name = "villain_brute"
    ARMOR = hexc("#3D3750")
    ARMOR_L = hexc("#61597E")
    ARMOR_D = hexc("#252134")
    PURPLE = hexc("#7A46A8")
    HORN = hexc("#E2DDD0")
    HORN_D = hexc("#B0A89A")
    EYE_GLOW = hexc("#FFE03B")
    EYE_CORE = hexc("#FFFBE0")

    hip_y = -282.0
    sit_drop = 150.0
    shoulder = (122.0, -546.0)
    l_upper, l_fore = 114.0, 110.0
    arm_w = 56.0
    arm_col = ARMOR
    neck = (0.0, -570.0)
    hand_r_px = 40.0
    shadow_rx = 185.0

    def __init__(self):
        super().__init__()
        self.defaults.update(dict(
            arm_l_sh=20.0, arm_l_el=-16.0, arm_r_sh=20.0, arm_r_el=-16.0,
            hand_l="fist", hand_r="fist",
            brow=-0.9, mouth="frown",
        ))
        self.exprs["rage"] = dict(self.exprs["determined"], brow=-1.0, lid=0.22, mouth="cry")
        self.exprs["menace"] = dict(self.exprs["determined"], brow=-0.85, lid=0.28, mouth="grin")

        P = self.poses
        P["stand"] = dict(
            sit=0.0, lean=4.0, bob=0.0,
            arm_l_sh=20, arm_l_el=-16, arm_r_sh=20, arm_r_el=-16,
            arm_l_tgt=None, arm_r_tgt=None, arm_l_back=False, arm_r_back=False,
            hand_l="fist", hand_r="fist",
            leg_l_hip=12, leg_l_knee=8, leg_r_hip=12, leg_r_knee=8,
            prop_l=None, prop_r=None, prop_mid=None,
            head_tilt=4, head_dy=6, legs_hidden=False,
        )
        # Giant forward haymaker punch!
        P["smash_punch"] = dict(
            P["stand"], lean=14,
            arm_l_sh=32, arm_l_el=-52, hand_l="fist",
            arm_r_sh=74, arm_r_el=28, hand_r="fist",
            leg_l_hip=22, leg_l_knee=16, leg_r_hip=14, leg_r_knee=12,
            head_tilt=6, head_dy=8,
        )
        # Arms raised roaring in fury!
        P["roar_rage"] = dict(
            P["stand"], lean=-6,
            arm_l_sh=136, arm_l_el=-24, hand_l="fist",
            arm_r_sh=136, arm_r_el=-24, hand_r="fist",
            leg_l_hip=16, leg_l_knee=10, leg_r_hip=16, leg_r_knee=10,
            head_tilt=-12, head_dy=-6,
        )

    def draw_arm_tube(self, ctx, S, E, W):
        # Seamless heavy steel arm + crisp straight-cut armored gauntlet cuff (no pill bump!)
        tube(ctx, [S, E, W], self.arm_w, self.ARMOR, lw=4.0)
        cuff = (E[0] + (W[0] - E[0]) * 0.25, E[1] + (W[1] - E[1]) * 0.25)
        _draw_segment_sleeve(ctx, cuff, W, self.arm_w + 10.0, self.ARMOR_L, lw=4.0)
        # bold purple forearm collar band
        mid = (E[0] + (W[0] - E[0]) * 0.44, E[1] + (W[1] - E[1]) * 0.44)
        dx, dy = W[0] - E[0], W[1] - E[1]
        L = max(1e-3, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        hw = (self.arm_w + 9.0) * 0.5
        line(ctx, mid[0] - nx * hw, mid[1] - ny * hw, mid[0] + nx * hw, mid[1] + ny * hw, lw=8.0, col=self.PURPLE)

    def draw_hand(self, ctx, shape, side, st):
        r = self.hand_r_px
        ellipse(ctx, 0, 20, r * 1.15, r * 1.05)
        fill_ink(ctx, self.ARMOR_L, lw=4.0)
        ctx.rectangle(-r * 0.85, 22, r * 1.7, 16)
        fill_ink(ctx, self.PURPLE, lw=2.8)
        for kx in (-r * 0.52, 0, r * 0.52):
            ellipse(ctx, kx, 30, 4.5, 4.5)
            fill_ink(ctx, self.ARMOR_D, lw=1.6)
        if shape == "open":
            for kx in (-20, -7, 7, 20):
                line(ctx, kx, 36, kx, 50, lw=5.5, col=INK)

    def draw_legs(self, ctx, st):
        bob = st["bob"]
        for side in (-1, 1):
            key = "l" if side < 0 else "r"
            hip = (side * 54, -276 + bob)
            d1 = limb_dir(st[f"leg_{key}_hip"], side)
            knee = (hip[0] + d1[0] * 130, hip[1] + d1[1] * 130)
            d2 = limb_dir(st[f"leg_{key}_hip"] - st[f"leg_{key}_knee"], side)
            ankle = (knee[0] + d2[0] * 130, knee[1] + d2[1] * 130)
            tube(ctx, [hip, knee, ankle], 58, self.ARMOR, lw=4.0)
            ellipse(ctx, knee[0], knee[1], 36, 26)
            fill_ink(ctx, self.PURPLE, lw=3.2)
            ellipse(ctx, ankle[0] + side * 18, ankle[1] + 4, 62, 24)
            fill_ink(ctx, self.ARMOR_D, lw=4.0)
            ellipse(ctx, ankle[0] + side * 26, ankle[1] - 4, 34, 12)
            fill_ink(ctx, self.ARMOR_L, lw=2.6)

    def draw_torso(self, ctx, st):
        ctx.move_to(-124, -562)
        ctx.line_to(-52, -606)
        ctx.line_to(52, -606)
        ctx.line_to(124, -562)
        ctx.line_to(98, -280)
        ctx.line_to(-98, -280)
        ctx.close_path()
        fill_ink(ctx, self.ARMOR, lw=4.2)

        for side in (-1, 1):
            ellipse(ctx, side * 124, -542, 48, 38, rot=side * 0.22)
            fill_ink(ctx, self.ARMOR_L, lw=3.8)
            ctx.move_to(side * 126, -578)
            ctx.line_to(side * 158, -602)
            ctx.line_to(side * 152, -552)
            ctx.close_path()
            fill_ink(ctx, self.PURPLE, lw=3.2)

        ctx.move_to(-96, -536)
        ctx.line_to(96, -536)
        ctx.line_to(74, -418)
        ctx.line_to(0, -392)
        ctx.line_to(-74, -418)
        ctx.close_path()
        fill_ink(ctx, self.ARMOR_L, lw=3.4)
        # subtle metallic steel highlight sheen on upper chest
        ctx.move_to(-76, -526)
        ctx.line_to(76, -526)
        ctx.line_to(64, -504)
        ctx.line_to(-64, -504)
        ctx.close_path()
        fill_only(ctx, hexc("#867DA4"), 0.42)

        ctx.move_to(-46, -504)
        ctx.line_to(46, -504)
        ctx.line_to(26, -448)
        ctx.line_to(0, -432)
        ctx.line_to(-26, -448)
        ctx.close_path()
        fill_ink(ctx, self.PURPLE, lw=3.0)

        for ay in (-382, -346):
            ctx.rectangle(-66, ay, 132, 22)
            fill_ink(ctx, self.ARMOR_D, lw=2.8)
        ctx.rectangle(-98, -314, 196, 36)
        fill_ink(ctx, self.PURPLE, lw=3.6)
        ctx.rectangle(-26, -320, 52, 46)
        fill_ink(ctx, self.ARMOR_L, lw=3.0)

        for rx, ry in ((-74, -522), (74, -522), (-60, -432), (60, -432)):
            ellipse(ctx, rx, ry, 5.0, 5.0)
            fill_ink(ctx, self.ARMOR_D, lw=1.8)

    def draw_head(self, ctx, st):
        turn = clamp(st["head_turn"], -1, 1)
        fx = turn * 18.0

        ctx.move_to(-74 + turn * 4, -22)
        ctx.line_to(-82 + turn * 4, -108)
        ctx.curve_to(-78 + turn * 4, -182, -38 + turn * 4, -206, 0 + turn * 4, -204)
        ctx.curve_to(38 + turn * 4, -206, 78 + turn * 4, -182, 82 + turn * 4, -108)
        ctx.line_to(74 + turn * 4, -22)
        ctx.curve_to(34 + turn * 4, -4, -34 + turn * 4, -4, -74 + turn * 4, -22)
        ctx.close_path()
        fill_ink(ctx, self.ARMOR, lw=4.2)

        ctx.move_to(fx - 64, -138)
        ctx.line_to(fx + 64, -138)
        ctx.line_to(fx + 52, -182)
        ctx.line_to(fx - 52, -182)
        ctx.close_path()
        fill_ink(ctx, self.ARMOR_L, lw=3.2)

        ctx.move_to(fx - 58, -134)
        ctx.line_to(fx + 58, -134)
        ctx.line_to(fx + 52, -92)
        ctx.line_to(fx - 52, -92)
        ctx.close_path()
        fill_ink(ctx, hexc("#14111C"), lw=3.2)

        br = st["brow"]
        eo = clamp(st["eye_open"], 0.1, 1.1)
        for side in (-1, 1):
            ex = fx + side * 27
            ey = -113
            g = cairo.RadialGradient(ex, ey, 3, ex, ey, 26)
            g.add_color_stop_rgba(0, 1.0, 0.88, 0.22, 0.65)
            g.add_color_stop_rgba(1, 1.0, 0.88, 0.22, 0.0)
            ctx.set_source(g)
            ellipse(ctx, ex, ey, 26, 20)
            ctx.fill()
            in_y = ey - 9 * eo - 8 * br
            out_y = ey - 13 * eo + 8 * br
            ctx.move_to(ex - side * 16, in_y)
            ctx.line_to(ex + side * 18, out_y)
            ctx.line_to(ex + side * 14, ey + 9 * eo)
            ctx.line_to(ex - side * 14, ey + 8 * eo)
            ctx.close_path()
            fill_ink(ctx, self.EYE_GLOW, lw=2.2, ink=hexc("#8A5400"))
            ellipse(ctx, ex + st["pupil_x"] * 5, ey + st["pupil_y"] * 3, 5.5, 4.0)
            fill_only(ctx, self.EYE_CORE, 0.95)

        m = st["mouth"]
        talk = st.get("talk", 0.0)
        if talk > 0.05 and m in ("neutral", "frown"):
            m = "talk"
        my = -52
        if m in ("cry", "o", "talk"):
            mh = 28 if m == "cry" else (10 + 18 * talk if m == "talk" else 20)
            ctx.rectangle(fx - 38, my - mh * 0.55, 76, mh)
            fill_ink(ctx, hexc("#5E1824"), lw=3.2)
            for tx in (-28, -14, 0, 14, 28):
                ctx.move_to(fx + tx - 6, my - mh * 0.55)
                ctx.line_to(fx + tx, my - mh * 0.55 + 9)
                ctx.line_to(fx + tx + 6, my - mh * 0.55)
                ctx.close_path()
                fill_only(ctx, (1, 1, 1))
                ctx.move_to(fx + tx - 6, my + mh * 0.45)
                ctx.line_to(fx + tx, my + mh * 0.45 - 8)
                ctx.line_to(fx + tx + 6, my + mh * 0.45)
                ctx.close_path()
                fill_only(ctx, (1, 1, 1))
        else:
            ctx.move_to(fx - 38, my - 10)
            ctx.line_to(fx + 38, my - 10)
            ctx.line_to(fx + 32, my + 12)
            ctx.line_to(fx - 32, my + 12)
            ctx.close_path()
            fill_ink(ctx, hexc("#F4F2EA"), lw=3.0)
            line(ctx, fx - 35, my + 1, fx + 35, my + 1, lw=2.4)
            for tx in (-20, -6, 8, 22):
                line(ctx, fx + tx, my - 9, fx + tx, my + 11, lw=2.2)

        hx = fx + turn * 4
        ctx.move_to(hx - 18, -158)
        ctx.curve_to(hx - 14, -210, hx + 2, -254, hx + 18 + turn * 16, -274)
        ctx.curve_to(hx + 16 + turn * 8, -226, hx + 20, -184, hx + 18, -158)
        ctx.close_path()
        fill_ink(ctx, self.HORN, lw=3.8)
        ctx.move_to(hx + 2, -162)
        ctx.curve_to(hx + 6, -206, hx + 12 + turn * 8, -238, hx + 17 + turn * 14, -268)
        stroke(ctx, lw=3.0, col=self.HORN_D)

        ctx.move_to(hx - 10, -90)
        ctx.line_to(hx, -116)
        ctx.line_to(hx + 10, -90)
        ctx.close_path()
        fill_ink(ctx, self.HORN, lw=2.8)

    def draw_lying(self, ctx, st):
        self.draw_local(ctx, st)


SPIDEY_CAST = {
    "spiderman": SpiderMan,
    "uncle_ben": UncleBen,
    "scared_kid": ScaredKid,
    "villain_brute": VillainBrute,
}
