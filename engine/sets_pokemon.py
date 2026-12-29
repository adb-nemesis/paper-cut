#!/usr/bin/env python3
"""
engine/sets_pokemon.py — Vibrant clean-cel recurring procedural sets for Episode 010
("Why Pikachu Refused to Go Inside His Pokéball").

Registers via toon_sets.register_set(name, draw_fn, fg_fn):
  * poke_road     — Iconic Kanto grassy route + dirt path + wooden signpost/trees
                    (tod="day" sunny green hills & puffy clouds; tod="sunset" golden sky;
                     tod="night" / storm=True luminous electric storm-indigo sky, puddles & rain)
  * poke_hospital — Warm cozy sunlit pediatric hospital bedroom
                    (tod="day" sunlit cream walls, curtains, cozy bed on right x=640..1040,
                     nightstand w/ sunny flower & bandage tape; tod="night" cool blue rainy
                     moonlight window; empty=True heartbreaking empty made bed + dusty floor!)

Floor starts at y=1090, leaving y=1090..1920 open and clean for characters & karaoke captions.
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageFilter

from toon_rig import INK, cairo, ellipse, fill_ink, fill_only, hexc, line, mix, stroke
from toon_sets import register_set

W, H = 1080, 1920


def _vgrad(ctx, x, y, w, h, c0, c1):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def _surf_to_blurred_rgba(surf, radius: int = 9) -> Image.Image:
    surf.flush()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, W, 4)
    rgba = np.concatenate([a[:, :, [2, 1, 0]], a[:, :, 3:4]], axis=2).copy()
    al = rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgba[:, :, :3] = np.clip(rgba[:, :, :3].astype(np.float32) / np.maximum(al, 1e-3), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(radius))


def _draw_cloud(ctx, cx, cy, s, col, shade_col=None, alpha=0.95):
    blobs = ((-58, 12, 44, 34), (-14, -12, 56, 44), (42, -4, 48, 38), (74, 16, 36, 28), (6, 20, 62, 30))
    if shade_col is not None:
        for dx, dy, rx, ry in blobs:
            ellipse(ctx, cx + dx * s, cy + (dy + 10) * s, rx * s, ry * s)
            fill_only(ctx, shade_col, alpha * 0.72)
    for dx, dy, rx, ry in blobs:
        ellipse(ctx, cx + dx * s, cy + dy * s, rx * s, ry * s)
        fill_only(ctx, col, alpha)


def _draw_kanto_tree(ctx, tx, ty, s, crown, hi, trunk, ink):
    """Chunky clean-cel Kanto Route 1 tree."""
    ctx.rectangle(tx - 24 * s, ty - 140 * s, 48 * s, 145 * s)
    fill_ink(ctx, trunk, lw=3.0, ink=ink)
    # layered leafy crown puffs
    puffs = ((-56, -150, 56, 50), (54, -148, 56, 48), (-34, -214, 58, 52),
             (36, -210, 56, 50), (0, -250, 62, 54), (0, -166, 68, 54))
    for dx, dy, rx, ry in puffs:
        ellipse(ctx, tx + dx * s, ty + dy * s, rx * s, ry * s)
        fill_ink(ctx, crown, lw=3.0, ink=ink)
    # crisp inner cel canopy fill & sunlit top highlight
    for dx, dy, rx, ry in ((-26, -206, 42, 34), (24, -202, 40, 32), (0, -242, 46, 36)):
        ellipse(ctx, tx + dx * s, ty + dy * s, rx * s, ry * s)
        fill_only(ctx, hi, 0.78)


# ===========================================================================
# 1. POKE_ROAD — Iconic Kanto Route 1 (day / sunset / luminous electric storm night)
# ===========================================================================
def draw_poke_road(ctx, tod: str = "day", storm: bool = False):
    is_storm = storm or (tod == "night")
    night = tod == "night"
    sun = tod == "sunset" and not storm
    ink = hexc("#1A1A2C") if is_storm else INK

    # ---- Sky (y = 0..760) ----
    if is_storm:
        # Luminous electric storm-indigo sky (high-contrast cel, NEVER murky black!)
        _vgrad(ctx, 0, 0, W, 820, hexc("#1B285C"), hexc("#4664A8"))
        # electric horizon glow behind clouds
        g = cairo.RadialGradient(540, 620, 40, 540, 620, 520)
        g.add_color_stop_rgba(0.0, 0.56, 0.74, 1.0, 0.36)
        g.add_color_stop_rgba(1.0, 0.30, 0.44, 0.78, 0.0)
        ctx.set_source(g)
        ctx.rectangle(0, 0, W, 860)
        ctx.fill()
        # dramatic billowing cel storm clouds with luminous silver-cyan cloud rims!
        _draw_cloud(ctx, 180, 210, 1.85, hexc("#354882"), hexc("#253464"), alpha=0.95)
        _draw_cloud(ctx, 790, 175, 1.95, hexc("#30437A"), hexc("#212F5C"), alpha=0.95)
        _draw_cloud(ctx, 510, 340, 2.05, hexc("#3F5592"), hexc("#2A3B6E"), alpha=0.92)
        # luminous silver-blue upper rim arcs on storm clouds
        for cx, cy, s in ((180, 210, 1.85), (790, 175, 1.95), (510, 340, 2.05)):
            ctx.move_to(cx - 58 * s, cy - 16 * s)
            ctx.curve_to(cx - 12 * s, cy - 52 * s, cx + 44 * s, cy - 42 * s, cx + 76 * s, cy - 12 * s)
            stroke(ctx, lw=4.5, col=hexc("#8EC2F4"), alpha=0.45)
        # crisp subtle distant lightning fork in upper-right storm sky
        if storm:
            bolt = [(750, 185), (710, 295), (748, 308), (692, 435), (722, 444), (674, 545)]
            ctx.move_to(*bolt[0])
            for p in bolt[1:]:
                ctx.line_to(*p)
            stroke(ctx, lw=12.0, col=hexc("#A8DCFF"), alpha=0.45)
            ctx.move_to(*bolt[0])
            for p in bolt[1:]:
                ctx.line_to(*p)
            stroke(ctx, lw=4.5, col=(1.0, 0.99, 0.92), alpha=0.92)
    elif sun:
        _vgrad(ctx, 0, 0, W, 820, hexc("#E57448"), hexc("#FDE49B"))
        # glowing warm setting sun halo
        g = cairo.RadialGradient(540, 620, 40, 540, 620, 360)
        g.add_color_stop_rgba(0.0, 1.0, 0.96, 0.76, 0.78)
        g.add_color_stop_rgba(1.0, 1.0, 0.76, 0.42, 0.0)
        ctx.set_source(g)
        ctx.arc(540, 620, 360, 0, 2 * math.pi)
        ctx.fill()
        ellipse(ctx, 540, 615, 76, 76)
        fill_only(ctx, hexc("#FFF6D4"), 0.95)
        _draw_cloud(ctx, 210, 230, 1.45, hexc("#FFE7BA"), hexc("#E89A6C"), alpha=0.92)
        _draw_cloud(ctx, 840, 190, 1.25, hexc("#FFE7BA"), hexc("#E89A6C"), alpha=0.90)
        _draw_cloud(ctx, 480, 360, 1.10, hexc("#FFF0CC"), hexc("#EAA476"), alpha=0.85)
    else:
        # Vibrant classic Kanto sunny blue sky + puffy white clouds!
        _vgrad(ctx, 0, 0, W, 820, hexc("#47AFF2"), hexc("#C6ECFF"))
        _draw_cloud(ctx, 220, 225, 1.55, (1.0, 1.0, 1.0), hexc("#B4DEF6"), alpha=0.98)
        _draw_cloud(ctx, 835, 195, 1.35, (1.0, 1.0, 1.0), hexc("#B4DEF6"), alpha=0.98)
        _draw_cloud(ctx, 560, 395, 1.05, (1.0, 1.0, 1.0), hexc("#BFE4F8"), alpha=0.94)

    # ---- Distant rolling Kanto hills (y = 580..1090) ----
    hill_far = hexc("#355C7A") if is_storm else hexc("#9AA84C") if sun else hexc("#7DD15E")
    hill_mid = hexc("#294C64") if is_storm else hexc("#7A943E") if sun else hexc("#5BB944")
    hill_hi = hexc("#43708E") if is_storm else hexc("#B6C05C") if sun else hexc("#9CE378")

    # far hill wave
    ctx.move_to(-20, 1090)
    ctx.line_to(-20, 740)
    ctx.curve_to(220, 595, 430, 635, 620, 710)
    ctx.curve_to(800, 625, 960, 630, W + 20, 700)
    ctx.line_to(W + 20, 1090)
    ctx.close_path()
    fill_ink(ctx, hill_far, lw=3.2, ink=ink)

    # charming tiny distant Pallet-style house on far right hill
    hx, hy = 768, 690
    ctx.rectangle(hx, hy - 34, 62, 42)
    fill_ink(ctx, hexc("#6E7FA4") if is_storm else hexc("#FCF8EE"), lw=2.4, ink=ink)
    ctx.move_to(hx - 10, hy - 34)
    ctx.line_to(hx + 31, hy - 68)
    ctx.line_to(hx + 72, hy - 34)
    ctx.close_path()
    fill_ink(ctx, hexc("#4C436A") if is_storm else hexc("#D84A44"), lw=2.4, ink=ink)
    ctx.rectangle(hx + 22, hy - 22, 18, 16)
    fill_ink(ctx, hexc("#F8DA78") if is_storm else hexc("#94D2F4"), lw=1.8, ink=ink)

    # mid rolling hills framing the road
    ctx.move_to(-20, 1090)
    ctx.line_to(-20, 825)
    ctx.curve_to(180, 745, 360, 845, 540, 885)
    ctx.curve_to(730, 845, 910, 755, W + 20, 815)
    ctx.line_to(W + 20, 1090)
    ctx.close_path()
    fill_ink(ctx, hill_mid, lw=3.4, ink=ink)
    # bright rim curve on hill top
    ctx.move_to(-10, 832)
    ctx.curve_to(180, 756, 360, 852, 540, 892)
    ctx.curve_to(730, 852, 910, 766, W + 10, 822)
    stroke(ctx, lw=6.0, col=hill_hi, alpha=0.55)

    # ---- Kanto Route trees + white roadside fence + wooden signpost ----
    tree_c = hexc("#214756") if is_storm else hexc("#628836") if sun else hexc("#46A43A")
    tree_hi = hexc("#346578") if is_storm else hexc("#88AC46") if sun else hexc("#74CD56")
    trunk = hexc("#3B3248") if is_storm else hexc("#8F5B36") if sun else hexc("#9A633C")
    _draw_kanto_tree(ctx, 84, 1055, 1.05, tree_c, tree_hi, trunk, ink)
    _draw_kanto_tree(ctx, 986, 1060, 1.12, tree_c, tree_hi, trunk, ink)
    _draw_kanto_tree(ctx, 842, 995, 0.72, tree_c, tree_hi, trunk, ink)

    # cute white wooden Kanto route fence on right edge
    fence_c = hexc("#667698") if is_storm else hexc("#F8E5C4") if sun else hexc("#FAF8F0")
    for fx in (765, 845, 925, 1005):
        ctx.rectangle(fx, 1012, 18, 82)
        fill_ink(ctx, fence_c, lw=2.6, ink=ink)
    for fy in (1028, 1062):
        ctx.rectangle(755, fy, 320, 14)
        fill_ink(ctx, fence_c, lw=2.4, ink=ink)

    # iconic wooden Route Signpost on left roadside (x=196..300)
    sign_w = hexc("#5B4C62") if is_storm else hexc("#C68B4E") if sun else hexc("#D09556")
    sign_d = hexc("#42364C") if is_storm else hexc("#9A6534") if sun else hexc("#A46E3A")
    ctx.rectangle(228, 932, 22, 162)
    fill_ink(ctx, sign_d, lw=3.0, ink=ink)
    # angled arrow signpost plank
    ctx.move_to(156, 940)
    ctx.line_to(306, 940)
    ctx.line_to(332, 974)
    ctx.line_to(306, 1008)
    ctx.line_to(156, 1008)
    ctx.close_path()
    fill_ink(ctx, sign_w, lw=3.2, ink=ink)
    # subtle carved wood lines on sign
    line(ctx, 176, 964, 286, 964, lw=3.0, col=sign_d)
    line(ctx, 176, 984, 260, 984, lw=3.0, col=sign_d)

    # grassy bush tufts along horizon y=1085
    bush_c = hexc("#244E5A") if is_storm else hexc("#6C9438") if sun else hexc("#50B23E")
    for bx, r in ((22, 46), (125, 38), (275, 32), (820, 36), (955, 48), (1055, 44)):
        ellipse(ctx, bx, 1085, r, r * 0.65)
        fill_ink(ctx, bush_c, lw=2.8, ink=ink)

    # ---- Open Foreground Ground (y = 1090..1920): Lush grass + Wide Kanto Dirt Road ----
    grass0 = hexc("#2A525E") if is_storm else hexc("#7FA63C") if sun else hexc("#64C248")
    grass1 = hexc("#1D3C4A") if is_storm else hexc("#61842D") if sun else hexc("#4AA236")
    _vgrad(ctx, 0, 1090, W, H - 1090, grass0, grass1)

    # wide gently curving Kanto dirt/mud path sweeping down the center (clean space for actors + captions!)
    road0 = hexc("#4A5A78") if is_storm else hexc("#DFB874") if sun else hexc("#E8C88C")
    road1 = hexc("#34415C") if is_storm else hexc("#C69854") if sun else hexc("#D0A96C")
    road_edge = hexc("#354558") if is_storm else hexc("#B88946") if sun else hexc("#BA9152")
    ctx.move_to(380, 1090)
    ctx.curve_to(255, 1320, 110, 1610, 35, H + 10)
    ctx.line_to(1045, H + 10)
    ctx.curve_to(970, 1610, 825, 1320, 700, 1090)
    ctx.close_path()
    g_rd = cairo.LinearGradient(0, 1090, 0, H)
    g_rd.add_color_stop_rgb(0, *road0)
    g_rd.add_color_stop_rgb(1, *road1)
    ctx.set_source(g_rd)
    ctx.fill_preserve()
    stroke(ctx, lw=4.0, col=road_edge)

    # soft sunlit/wet center path sheen
    ctx.move_to(445, 1090)
    ctx.curve_to(385, 1360, 290, 1620, 240, H)
    ctx.line_to(840, H)
    ctx.curve_to(790, 1620, 695, 1360, 635, 1090)
    ctx.close_path()
    fill_only(ctx, hexc("#7088B4") if is_storm else hexc("#FFF0C4"), 0.16 if is_storm else 0.22)

    # small clean roadside pebbles & cheerful route wildflowers (day/sunset) OR shimmering storm puddles!
    if is_storm:
        # luminous sky-reflecting storm puddles with crisp ripple rings!
        puddles = [(265, 1395, 108, 24), (775, 1465, 126, 28), (520, 1615, 148, 30)]
        for px, py, rx, ry in puddles:
            ellipse(ctx, px, py, rx, ry)
            fill_ink(ctx, hexc("#688AC4"), lw=2.4, ink=hexc("#263452"), alpha=0.82)
            ellipse(ctx, px - rx * 0.18, py - ry * 0.18, rx * 0.55, ry * 0.42)
            fill_only(ctx, hexc("#A6CEF6"), 0.45)
            # raindrop splash ripple ring
            ellipse(ctx, px + rx * 0.22, py + 2, rx * 0.26, ry * 0.36)
            stroke(ctx, lw=2.0, col=hexc("#DCEEFF"), alpha=0.72)
        # crisp subtle background storm rain lines across upper sky/hills
        if storm:
            rnd = random.Random(42)
            for _ in range(36):
                rx0 = rnd.uniform(0, W)
                ry0 = rnd.uniform(0, 1180)
                ln = rnd.uniform(42, 78)
                line(ctx, rx0, ry0, rx0 - ln * 0.28, ry0 + ln, lw=2.2, col=hexc("#B8DCFF"), alpha=0.38)
    else:
        # cheerful Kanto route wildflowers nestled in the grass verges (never blocking center road!)
        flowers = [
            (72, 1210, "#FFF6B8"), (134, 1285, "#FF8A8A"), (58, 1390, "#FFFFFF"),
            (108, 1510, "#FFE054"), (970, 1220, "#FFFFFF"), (1018, 1320, "#FFE054"),
            (946, 1420, "#FF8A8A"), (1012, 1545, "#FFF6B8"),
        ]
        for fx, fy, fc in flowers:
            ellipse(ctx, fx, fy, 11, 8)
            fill_ink(ctx, hexc(fc), lw=1.8, ink=ink)
            ellipse(ctx, fx, fy, 4, 3)
            fill_only(ctx, hexc("#F4B82C"))
        # tiny clean dirt pebbles near road borders
        for px, py, rx, ry in ((255, 1340, 14, 6), (820, 1410, 16, 7), (195, 1550, 12, 5), (875, 1580, 15, 6)):
            ellipse(ctx, px, py, rx, ry)
            fill_only(ctx, road_edge, 0.52)

    # horizon border crisp ground line
    line(ctx, 0, 1090, 380, 1090, lw=3.0, col=ink, alpha=0.55)
    line(ctx, 700, 1090, W, 1090, lw=3.0, col=ink, alpha=0.55)


def fg_poke_road(tod: str = "day") -> Image.Image:
    """Blurred Kanto grass blades & wildflower leaves tucked into bottom corners."""
    night = tod == "night"
    ink = hexc("#1A1A2C") if night else INK
    leaf = hexc("#204654") if night else hexc("#5E8232") if tod == "sunset" else hexc("#48A83A")
    leaf2 = hexc("#2E5F70") if night else hexc("#7BA240") if tod == "sunset" else hexc("#68C84E")
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    for side, ox in ((1, 35), (-1, W - 35)):
        for i, (dx, dy, ang, L) in enumerate(((0, 20, -0.35, 220), (45, 30, -0.10, 195), (90, 50, 0.20, 165))):
            bx, by = ox + side * dx, H + dy
            a = -math.pi / 2 + side * ang
            ellipse(ctx, bx + math.cos(a) * L * 0.55, by + math.sin(a) * L * 0.55, L * 0.52, 34, rot=a)
            fill_ink(ctx, leaf if i % 2 == 0 else leaf2, lw=4.0, ink=ink)
    return _surf_to_blurred_rgba(surf, radius=9)


# ===========================================================================
# 2. POKE_HOSPITAL — Warm Cozy Sunlit Pediatric Hospital Bedroom (day / night / empty!)
# ===========================================================================
def draw_poke_hospital(ctx, tod: str = "day", empty: bool = False):
    night = tod == "night"
    sun = tod == "sunset"
    ink = hexc("#1C1A2C") if night else INK

    # ---- Palette (warm sunlit cream in day; serene moonlit blue in night; muted dusty hush when empty!) ----
    if night:
        wall0, wall1 = hexc("#6574AA"), hexc("#526094")
        wain = hexc("#46597E")
        rail = hexc("#4E4A6C")
        floor0, floor1 = hexc("#5B6488"), hexc("#444C6E")
        curt = hexc("#4F6A8C")
        bed_frame = hexc("#7A86AA")
        sheet = hexc("#C6D2E8")
        quilt = hexc("#5274A6")
        wood = hexc("#5B5272")
    elif sun:
        wall0, wall1 = hexc("#FADFB2"), hexc("#F0CB92")
        wain = hexc("#D8D8B2")
        rail = hexc("#BA8856")
        floor0, floor1 = hexc("#E0BE86"), hexc("#CAA066")
        curt = hexc("#B4D4B0")
        bed_frame = hexc("#EDE2D0")
        sheet = hexc("#FFF6E6")
        quilt = hexc("#88B8D4")
        wood = hexc("#C48D56")
    else:
        wall0, wall1 = hexc("#FCF2DC"), hexc("#F2E2C2")
        wain = hexc("#D6EBDC")
        rail = hexc("#CFA06E")
        floor0, floor1 = hexc("#E8D2A8"), hexc("#D6BA8C")
        curt = hexc("#A8DCBE")
        bed_frame = hexc("#F0F2F4")
        sheet = hexc("#FFFFFF")
        quilt = hexc("#8AC4EA")
        wood = hexc("#D09B64")

    if empty:
        # subtle desaturated dusty quietness for "years later, the hospital room stood empty"
        dust = hexc("#9E9EA8") if not night else hexc("#3B4262")
        wall0 = mix(wall0, dust, 0.28)
        wall1 = mix(wall1, dust, 0.30)
        wain = mix(wain, dust, 0.32)
        floor0 = mix(floor0, dust, 0.28)
        floor1 = mix(floor1, dust, 0.30)
        quilt = mix(quilt, dust, 0.34)
        curt = mix(curt, dust, 0.32)

    # ---- Back wall + ceiling + pediatric wainscoting ----
    _vgrad(ctx, 0, 0, W, 1090, wall0, wall1)
    ctx.rectangle(0, 0, W, 112)
    fill_only(ctx, mix(wall0, ink, 0.08))
    ctx.rectangle(-10, 110, W + 20, 22)
    fill_ink(ctx, rail, lw=2.8, ink=ink)
    # lower pediatric mint/sage wainscoting
    ctx.rectangle(0, 760, W, 330)
    fill_only(ctx, wain)
    ctx.rectangle(-10, 748, W + 20, 20)
    fill_ink(ctx, rail, lw=2.8, ink=ink)
    # ceiling hospital curtain track rail above right bed
    line(ctx, 610, 165, 1060, 165, lw=5.5, col=hexc("#8A94A6") if not night else hexc("#3B4260"))
    for rx in (640, 740, 840, 940):
        line(ctx, rx, 132, rx, 165, lw=2.6, col=hexc("#8A94A6") if not night else hexc("#3B4260"))

    # ---- Big Sunlit / Rainy Moonlit Hospital Window (left-center x=105..520, y=235..735) ----
    wx0, wy0, wx1, wy1 = 105, 235, 520, 735
    ctx.rectangle(wx0 - 18, wy0 - 18, (wx1 - wx0) + 36, (wy1 - wy0) + 36)
    fill_ink(ctx, mix(rail, (1, 1, 1), 0.35), lw=3.2, ink=ink)
    ctx.save()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    ctx.clip()
    if night:
        # cool blue rainy night sky + glowing moon behind rain clouds + crisp rain streaks!
        _vgrad(ctx, wx0, wy0, wx1 - wx0, wy1 - wy0, hexc("#162456"), hexc("#3A5294"))
        ellipse(ctx, wx0 + 315, wy0 + 115, 42, 42)
        fill_only(ctx, hexc("#EEF4FF"), 0.92)
        g_m = cairo.RadialGradient(wx0 + 315, wy0 + 115, 36, wx0 + 315, wy0 + 115, 145)
        g_m.add_color_stop_rgba(0.0, 0.78, 0.88, 1.0, 0.40)
        g_m.add_color_stop_rgba(1.0, 0.78, 0.88, 1.0, 0.0)
        ctx.set_source(g_m)
        ctx.arc(wx0 + 315, wy0 + 115, 145, 0, 2 * math.pi)
        ctx.fill()
        _draw_cloud(ctx, wx0 + 135, wy0 + 135, 0.95, hexc("#2B3C72"), alpha=0.88)
        _draw_cloud(ctx, wx0 + 335, wy0 + 170, 0.82, hexc("#2B3C72"), alpha=0.82)
        # dark rainy tree canopy outside window
        for bx, r in ((wx0 + 75, 76), (wx0 + 195, 62), (wx0 + 360, 80)):
            ellipse(ctx, bx, wy1 - 28, r, r * 0.82)
            fill_ink(ctx, hexc("#213B52"), lw=2.4, ink=ink)
        # crisp diagonal rain streaks + tiny glass droplets!
        rnd = random.Random(7)
        for _ in range(28):
            rx = rnd.uniform(wx0 + 10, wx1 - 10)
            ry = rnd.uniform(wy0 + 10, wy1 - 45)
            line(ctx, rx, ry, rx - 16, ry + 48, lw=2.2, col=hexc("#A8CEFA"), alpha=0.65)
        for _ in range(12):
            ellipse(ctx, rnd.uniform(wx0 + 16, wx1 - 16), rnd.uniform(wy0 + 20, wy1 - 20), 3.0, 4.8)
            fill_only(ctx, hexc("#CBE4FF"), 0.55)
    else:
        c0 = hexc("#EA8858") if sun else hexc("#68BEF4")
        c1 = hexc("#FCE098") if sun else hexc("#D8F4FF")
        _vgrad(ctx, wx0, wy0, wx1 - wx0, wy1 - wy0, c0, c1)
        _draw_cloud(ctx, wx0 + 135, wy0 + 120, 0.88, (1.0, 1.0, 1.0), hexc("#C4E4F8") if not sun else None,
                    alpha=0.92 if not sun else 0.72)
        _draw_cloud(ctx, wx0 + 320, wy0 + 80, 0.65, (1.0, 1.0, 1.0), alpha=0.85)
        # cheerful green outdoor trees & distant hills outside the hospital window!
        bush_c = hexc("#869E42") if sun else hexc("#66C452")
        for bx, r in ((wx0 + 75, 76), (wx0 + 195, 62), (wx0 + 360, 82)):
            ellipse(ctx, bx, wy1 - 26, r, r * 0.82)
            fill_ink(ctx, bush_c, lw=2.4, ink=ink)
    ctx.restore()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    stroke(ctx, lw=3.2, col=ink)
    # window mullions + sill
    ctx.rectangle((wx0 + wx1) / 2 - 6, wy0, 12, wy1 - wy0)
    fill_ink(ctx, mix(rail, (1, 1, 1), 0.35), lw=2.4, ink=ink)
    ctx.rectangle(wx0, wy0 + 230, wx1 - wx0, 12)
    fill_ink(ctx, mix(rail, (1, 1, 1), 0.35), lw=2.4, ink=ink)
    ctx.rectangle(wx0 - 28, wy1 + 14, (wx1 - wx0) + 56, 20)
    fill_ink(ctx, rail, lw=2.8, ink=ink)

    # soft pulled-back hospital curtains framing left & right edges of window
    for sx, flip in ((wx0 - 22, 1), (wx1 + 22, -1)):
        ctx.move_to(sx, wy0 - 26)
        ctx.line_to(sx + flip * 62, wy0 - 26)
        ctx.curve_to(sx + flip * 46, wy0 + 190, sx + flip * 66, wy0 + 360, sx + flip * 52, wy1 + 42)
        ctx.line_to(sx, wy1 + 42)
        ctx.close_path()
        fill_ink(ctx, curt, lw=3.0, ink=ink)
        ctx.move_to(sx + flip * 24, wy0 - 16)
        ctx.curve_to(sx + flip * 18, wy0 + 200, sx + flip * 30, wy0 + 360, sx + flip * 22, wy1 + 36)
        stroke(ctx, lw=1.8, col=mix(curt, ink, 0.25))
    ctx.rectangle(wx0 - 34, wy0 - 34, (wx1 - wx0) + 68, 14)
    fill_ink(ctx, rail, lw=2.4, ink=ink)

    # ---- Cozy hospital wall clock + framed sunny kid drawing above bed ----
    ellipse(ctx, 640, 265, 36, 36)
    fill_ink(ctx, mix(wall0, (1, 1, 1), 0.65), lw=3.0, ink=ink)
    line(ctx, 640, 265, 640, 240, lw=2.8, col=ink)
    line(ctx, 640, 265, 658, 272, lw=2.8, col=ink)

    # sweet framed yellow-hill child's drawing on right wall (x=760..950, y=275..425)
    ctx.rectangle(765, 275, 185, 148)
    fill_ink(ctx, wood, lw=3.0, ink=ink)
    ctx.rectangle(781, 291, 153, 116)
    fill_ink(ctx, hexc("#5B6E96") if night else hexc("#DDF2FF"), lw=2.2, ink=ink)
    # tiny green hill + sunny yellow sun inside child's framed painting
    ctx.move_to(781, 407)
    ctx.curve_to(825, 358, 895, 360, 934, 407)
    ctx.close_path()
    fill_only(ctx, hexc("#3C6264") if night else hexc("#74C858"))
    ellipse(ctx, 896, 324, 14, 14)
    fill_only(ctx, hexc("#F6D452") if not night else hexc("#C8B874"))
    # subtle medical wall chart / pediatric red-cross plaque near left edge (x=22..72)
    ctx.rectangle(18, 350, 56, 72)
    fill_ink(ctx, hexc("#A8B4D4") if night else hexc("#FFFFFF"), lw=2.6, ink=ink)
    ctx.rectangle(41, 368, 10, 34)
    fill_only(ctx, hexc("#D94A4A") if not night else hexc("#88465A"))
    ctx.rectangle(29, 380, 34, 10)
    fill_only(ctx, hexc("#D94A4A") if not night else hexc("#88465A"))

    # ---- Baseboard (y=1070..1090) & Warm Hospital Floor (y=1090..1920) ----
    ctx.rectangle(-10, 1070, W + 20, 22)
    fill_ink(ctx, rail, lw=2.8, ink=ink)
    _vgrad(ctx, 0, 1090, W, H - 1090, floor0, floor1)
    # perspective clean maple floor lines
    vp = (540, 480)
    for xt in range(-180, W + 220, 145):
        xb = vp[0] + (xt - vp[0]) * (H - vp[1]) / (1090 - vp[1])
        line(ctx, xt, 1090, xb, H, lw=2.0, col=mix(floor1, ink, 0.35), alpha=0.42)
    for y in (1235, 1420, 1640, 1860):
        line(ctx, 0, y, W, y, lw=1.8, col=mix(floor1, ink, 0.35), alpha=0.28)

    # ---- Bedside Nightstand (x=512..626, y=878..1110) ----
    nx0, ny0, nw, nh = 512, 878, 114, 224
    # subtle floor contact shadow under nightstand
    ellipse(ctx, nx0 + nw / 2, ny0 + nh + 2, 64, 14)
    fill_only(ctx, ink, 0.16)
    ctx.rectangle(nx0, ny0, nw, nh)
    fill_ink(ctx, wood, lw=3.0, ink=ink)
    ctx.rectangle(nx0 - 8, ny0 - 12, nw + 16, 18)
    fill_ink(ctx, mix(wood, (1, 1, 1), 0.18), lw=2.8, ink=ink)
    for dy in (ny0 + 22, ny0 + 110):
        ctx.rectangle(nx0 + 12, dy, nw - 24, 72)
        fill_ink(ctx, mix(wood, (1, 1, 1), 0.08), lw=2.4, ink=ink)
        ellipse(ctx, nx0 + nw / 2, dy + 36, 6.5, 6.5)
        fill_ink(ctx, hexc("#E8C464") if not night else hexc("#88829E"), lw=2.0, ink=ink)

    # Nightstand props: cozy lamp + sunny yellow flower + bandage tape roll (GONE when empty=True!)
    if not empty:
        # little glowing bedside lamp on left of nightstand
        lx, ly = nx0 + 34, ny0 - 12
        ctx.rectangle(lx - 14, ly - 10, 28, 10)
        fill_ink(ctx, hexc("#E4C476") if not night else hexc("#7E7692"), lw=2.2, ink=ink)
        line(ctx, lx, ly - 10, lx, ly - 40, lw=5.0, col=ink)
        ctx.move_to(lx - 24, ly - 38)
        ctx.line_to(lx - 14, ly - 76)
        ctx.line_to(lx + 14, ly - 76)
        ctx.line_to(lx + 24, ly - 38)
        ctx.close_path()
        fill_ink(ctx, hexc("#FFF0B0") if night else hexc("#F8E4A8"), lw=2.6, ink=ink)
        if night:
            # warm soft bedside lamp glow contrasting cool blue rain outside!
            lg = cairo.RadialGradient(lx, ly - 52, 8, lx, ly - 52, 165)
            lg.add_color_stop_rgba(0.0, 1.0, 0.88, 0.48, 0.56)
            lg.add_color_stop_rgba(1.0, 1.0, 0.82, 0.36, 0.0)
            ctx.set_source(lg)
            ctx.arc(lx, ly - 52, 165, 0, 2 * math.pi)
            ctx.fill()
        # sunny yellow flower in clear glass vase (warm symbol of Pikachu!)
        vx, vy = nx0 + 84, ny0 - 12
        ctx.move_to(vx - 11, vy)
        ctx.line_to(vx - 8, vy - 32)
        ctx.line_to(vx + 8, vy - 32)
        ctx.line_to(vx + 11, vy)
        ctx.close_path()
        fill_ink(ctx, hexc("#BCE2F6") if not night else hexc("#6E88AE"), lw=2.2, ink=ink)
        line(ctx, vx, vy - 32, vx + 3, vy - 56, lw=3.0, col=hexc("#4A9E42"))
        for a in range(6):
            ang = a * math.pi / 3.0
            ellipse(ctx, vx + 3 + math.cos(ang) * 9, vy - 60 + math.sin(ang) * 9, 6, 4.5, rot=ang)
            fill_ink(ctx, hexc("#FAD63C"), lw=1.6, ink=ink)
        ellipse(ctx, vx + 3, vy - 60, 5, 5)
        fill_ink(ctx, hexc("#D8742C"), lw=1.6, ink=ink)
        # tiny beige bandage tape roll resting beside vase!
        ellipse(ctx, nx0 + 62, ny0 - 16, 11, 7)
        fill_ink(ctx, hexc("#EDD4A4"), lw=2.0, ink=ink)
        ellipse(ctx, nx0 + 62, ny0 - 16, 4.5, 2.8)
        fill_ink(ctx, wood, lw=1.4, ink=ink)
    else:
        # turned-off dusty lamp silhouette only, empty vase spot
        lx, ly = nx0 + 34, ny0 - 12
        ctx.rectangle(lx - 14, ly - 10, 28, 10)
        fill_ink(ctx, hexc("#8B8690"), lw=2.2, ink=ink)
        line(ctx, lx, ly - 10, lx, ly - 40, lw=4.5, col=ink)
        ctx.move_to(lx - 24, ly - 38)
        ctx.line_to(lx - 14, ly - 76)
        ctx.line_to(lx + 14, ly - 76)
        ctx.line_to(lx + 24, ly - 38)
        ctx.close_path()
        fill_ink(ctx, hexc("#B8B4AC") if not night else hexc("#5B607C"), lw=2.4, ink=ink)

    # ---- COZY HOSPITAL BED ON THE RIGHT (x = 640..1040!) ----
    # Headboard on the far right (x=995..1040) so YoungTrainer sits propped facing left toward Pikachu!
    bx0, bx1 = 640, 1040
    bed_top = 958
    bed_bot = 1054
    # clear dark under-bed shadow gap on floor (for the silent taped Pokéball rolling under the bed!)
    ctx.move_to(bx0 + 10, bed_bot)
    ctx.line_to(bx1 - 10, bed_bot)
    ctx.line_to(bx1 + 12, 1152)
    ctx.line_to(bx0 - 12, 1152)
    ctx.close_path()
    fill_only(ctx, hexc("#1A1A28"), 0.42 if not night else 0.55)
    # headboard (tall right hospital metal/wood post) & footboard (left)
    ctx.rectangle(bx1 - 36, 774, 36, 376)
    fill_ink(ctx, bed_frame, lw=3.2, ink=ink)
    ctx.rectangle(bx1 - 44, 766, 52, 22)
    fill_ink(ctx, mix(bed_frame, wood, 0.35), lw=3.0, ink=ink)
    ctx.rectangle(bx0, 882, 28, 268)
    fill_ink(ctx, bed_frame, lw=3.2, ink=ink)
    ctx.rectangle(bx0 - 6, 874, 40, 18)
    fill_ink(ctx, mix(bed_frame, wood, 0.35), lw=2.8, ink=ink)

    # plump white hospital pillow propped against right headboard
    if empty:
        # crisply flattened untouched pillow
        ellipse(ctx, 944, bed_top - 10, 56, 22, rot=-0.12)
        fill_ink(ctx, sheet, lw=3.0, ink=ink)
    else:
        # cozy fluffy propped pillow ready for YoungTrainer
        ellipse(ctx, 948, bed_top - 34, 52, 46, rot=-0.35)
        fill_ink(ctx, sheet, lw=3.0, ink=ink)
        ellipse(ctx, 938, bed_top - 40, 26, 18, rot=-0.35)
        fill_only(ctx, (1.0, 1.0, 1.0), 0.55)

    # mattress & bed frame rail (raised slightly so under-bed space is cleanly readable!)
    ctx.rectangle(bx0 + 22, bed_top, (bx1 - bx0) - 54, 58)
    fill_ink(ctx, sheet, lw=3.2, ink=ink)
    if empty:
        # HEARTBREAKING EMPTY MADE BED: smooth, taut, perfectly flat folded hospital blanket!
        ctx.rectangle(bx0 + 22, bed_top + 6, (bx1 - bx0) - 110, 52)
        fill_ink(ctx, quilt, lw=3.0, ink=ink)
        # crisp white top fold band
        ctx.rectangle(bx1 - 114, bed_top + 6, 32, 52)
        fill_ink(ctx, sheet, lw=2.6, ink=ink)
    else:
        # warm slightly rumpled cozy blue hospital quilt
        ctx.move_to(bx0 + 22, bed_top + 58)
        ctx.line_to(bx0 + 22, bed_top + 4)
        ctx.curve_to(bx0 + 120, bed_top - 14, bx0 + 220, bed_top + 8, bx1 - 105, bed_top - 4)
        ctx.line_to(bx1 - 92, bed_top + 58)
        ctx.close_path()
        fill_ink(ctx, quilt, lw=3.0, ink=ink)
        line(ctx, bx0 + 82, bed_top + 14, bx0 + 108, bed_top + 48, lw=2.2, col=mix(quilt, ink, 0.25))
        line(ctx, bx0 + 188, bed_top + 16, bx0 + 206, bed_top + 50, lw=2.2, col=mix(quilt, ink, 0.25))

    # hospital bed lower side rail + casters (leaves clear dark gap beneath!)
    ctx.rectangle(bx0 + 14, bed_top + 54, (bx1 - bx0) - 34, 34)
    fill_ink(ctx, bed_frame, lw=3.2, ink=ink)
    for wx in (bx0 + 14, bx1 - 18):
        ellipse(ctx, wx, 1154, 13, 13)
        fill_ink(ctx, hexc("#4A4E5C"), lw=2.4, ink=ink)

    # ---- Atmospheric window light shaft across floor (and dusty floor specks when empty=True!) ----
    ctx.move_to(wx0 + 10, 1092)
    ctx.line_to(wx1 - 10, 1092)
    ctx.line_to(wx1 + 250, 1740)
    ctx.line_to(wx0 + 90, 1740)
    ctx.close_path()
    g_beam = cairo.LinearGradient(0, 1092, 0, 1740)
    if night:
        g_beam.add_color_stop_rgba(0.0, 0.72, 0.86, 1.0, 0.26)
        g_beam.add_color_stop_rgba(1.0, 0.72, 0.86, 1.0, 0.0)
    elif sun:
        g_beam.add_color_stop_rgba(0.0, 1.0, 0.84, 0.48, 0.36)
        g_beam.add_color_stop_rgba(1.0, 1.0, 0.84, 0.48, 0.0)
    else:
        g_beam.add_color_stop_rgba(0.0, 1.0, 0.96, 0.80, 0.36 if not empty else 0.26)
        g_beam.add_color_stop_rgba(1.0, 1.0, 0.96, 0.80, 0.0)
    ctx.set_source(g_beam)
    ctx.fill()

    if empty:
        # soft quiet floating dust motes in the light beam + delicate wispy floor dust specks!
        rnd = random.Random(101)
        for _ in range(34):
            dx = rnd.uniform(135, 780)
            dy = rnd.uniform(480, 1560)
            r = rnd.uniform(1.8, 4.2)
            ellipse(ctx, dx, dy, r, r)
            fill_only(ctx, (1.0, 0.98, 0.92) if not night else hexc("#C8D8F6"), 0.50)
        # subtle organic dust wisps along baseboards & under the bed (never clunky grey discs!)
        dust_col = hexc("#8E867A") if not night else hexc("#2B314A")
        for px, py, w in ((220, 1280, 95), (480, 1410, 110), (700, 1168, 72), (860, 1162, 65)):
            ctx.move_to(px - w * 0.5, py)
            ctx.curve_to(px - w * 0.15, py - 6, px + w * 0.15, py + 5, px + w * 0.5, py - 2)
            stroke(ctx, lw=5.0, col=dust_col, alpha=0.20)
            for k in range(3):
                ellipse(ctx, px + (k - 1) * 22, py + (k % 2) * 5 - 2, 7, 3.5)
                fill_only(ctx, dust_col, 0.18)
        # faint empty pale ring on nightstand where the sunny flower vase used to sit
        ellipse(ctx, nx0 + 84, ny0 - 10, 14, 4.5)
        stroke(ctx, lw=1.6, col=hexc("#FFFFFF"), alpha=0.28)
        # subtle quiet dust cobweb in upper-right corner
        for a in range(5):
            ang = math.pi * 0.52 + a * 0.11
            line(ctx, W, 112, W + math.cos(ang) * 140, 112 + math.sin(ang) * 140,
                 lw=1.4, col=hexc("#CFCAC2"), alpha=0.45)


def fg_poke_hospital(tod: str = "day") -> Image.Image:
    """Blurred hospital curtain fold bottom-left + small clinic stool corner bottom-right."""
    night = tod == "night"
    ink = hexc("#1C1A2C") if night else INK
    curt = hexc("#465E80") if night else hexc("#98C9B0")
    stool = hexc("#4D4866") if night else hexc("#C69460")
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    # soft blurred curtain fold bottom-left
    ctx.move_to(-30, 1680)
    ctx.curve_to(110, 1730, 130, 1840, 115, H + 20)
    ctx.line_to(-30, H + 20)
    ctx.close_path()
    fill_ink(ctx, curt, lw=4.0, ink=ink)
    # soft blurred bedside stool edge bottom-right
    ellipse(ctx, 1030, 1860, 135, 58)
    fill_ink(ctx, stool, lw=4.0, ink=ink)
    return _surf_to_blurred_rgba(surf, radius=9)


# ---------------------------------------------------------------------------
# Auto-register sets into toon_sets on import!
# ---------------------------------------------------------------------------
register_set("poke_road", draw_poke_road, fg_poke_road)
register_set("poke_hospital", draw_poke_hospital, fg_poke_hospital)
