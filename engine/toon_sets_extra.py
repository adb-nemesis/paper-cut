#!/usr/bin/env python3
"""
engine/toon_sets_extra.py — Recurring procedural clean-cel sets for Tom & Jerry, Mr. Bean, and Dr. Doom.

Matches engine/toon_sets.py craft: warm dark-brown ink, soft gradients, consistent layout across
day / sunset / night palettes, open floor from y=1090 downward. Registered by engine/toon_sets.py.
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageFilter

from toon_rig import INK, cairo, ellipse, fill_ink, fill_only, hexc, line, mix, stroke

W, H = 1080, 1920


def _vgrad(ctx, x, y, w, h, c0, c1):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def _sky(ctx, tod, x0, y0, x1, y1, rain=False):
    if tod == "night":
        c0, c1 = hexc("#182552"), hexc("#354984")
    elif tod == "sunset":
        c0, c1 = hexc("#EA8858"), hexc("#FCD990")
    else:
        c0, c1 = hexc("#7DC1EC"), hexc("#DCF1FC")
    _vgrad(ctx, x0, y0, x1 - x0, y1 - y0, c0, c1)
    if tod == "night" and not rain:
        mx, my = x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.25
        ellipse(ctx, mx, my, 38, 38)
        fill_only(ctx, hexc("#FFF6D8"))
        rnd = random.Random(19)
        for _ in range(18):
            ellipse(ctx, rnd.uniform(x0 + 10, x1 - 10), rnd.uniform(y0 + 10, y0 + (y1 - y0) * 0.65), 2.3, 2.3)
            fill_only(ctx, (1, 1, 0.92), 0.85)
    elif rain:
        # stormy rain clouds
        for cx, cy, s in ((x0 + 120, y0 + 80, 1.0), (x0 + 340, y0 + 65, 1.1)):
            for dx, dy, r in ((-44, 8, 38), (0, -8, 48), (48, 8, 38)):
                ellipse(ctx, cx + dx * s, cy + dy * s, r * s, r * s * 0.72)
                fill_only(ctx, hexc("#39466E"), 0.85)
        for k in range(14):
            rx = x0 + (k * 43) % max(40, int(x1 - x0))
            ry = y0 + (k * 67) % max(40, int(y1 - y0))
            line(ctx, rx, ry, rx - 14, ry + 42, lw=2.2, col=hexc("#9BBCE6"), alpha=0.55)
    else:
        for cx, cy, s in ((x0 + 120, y0 + 95, 0.95), (x0 + 340, y0 + 65, 0.72)):
            for dx, dy, r in ((-38, 8, 32), (0, -10, 42), (42, 6, 32)):
                ellipse(ctx, cx + dx * s, cy + dy * s, r * s, r * s * 0.78)
                fill_only(ctx, (1, 1, 1), 0.88 if tod == "day" else 0.55)


# ===========================================================================
# 1. KITCHEN (Tom & Jerry — classic 1950s cozy kitchen with Jerry's mousehole!)
# ===========================================================================
def draw_kitchen(ctx, tod: str = "day", rain: bool = False, door_open: bool = False):
    night = tod == "night"
    sun = tod == "sunset"
    wall = hexc("#6E77A8") if night else hexc("#F6DFB0") if sun else hexc("#FAF0CE")
    wall2 = hexc("#5E6696") if night else hexc("#ECCB92") if sun else hexc("#F0E1B6")
    cab = hexc("#587586") if night else hexc("#A8C9A2") if sun else hexc("#AEE0C4")
    cab_d = hexc("#445C6C") if night else hexc("#86A882") if sun else hexc("#88C0A2")
    wood = hexc("#5C506E") if night else hexc("#BD844D") if sun else hexc("#C9925B")
    tile_a = hexc("#646E84") if night else hexc("#F2DFB4") if sun else hexc("#FAF4DC")
    tile_b = hexc("#4A5A6A") if night else hexc("#9EB492") if sun else hexc("#98CEB4")
    ink = hexc("#1E1A2A") if night else INK

    _vgrad(ctx, 0, 0, W, 1090, wall, wall2)
    # ceiling molding
    ctx.rectangle(0, 0, W, 110)
    fill_only(ctx, mix(wall, ink, 0.1))
    ctx.rectangle(-10, 110, W + 20, 22)
    fill_ink(ctx, wood, lw=3.0, ink=ink)

    # center kitchen window
    wx0, wy0, wx1, wy1 = 290, 260, 740, 700
    ctx.rectangle(wx0 - 20, wy0 - 20, wx1 - wx0 + 40, wy1 - wy0 + 40)
    fill_ink(ctx, wood, lw=3.2, ink=ink)
    ctx.save()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    ctx.clip()
    _sky(ctx, tod, wx0, wy0, wx1, wy1, rain=rain)
    # backyard bush + white picket fence
    bush = hexc("#2E4848") if night else hexc("#7BA648") if sun else hexc("#6EC258")
    for bx, r in ((wx0 + 70, 68), (wx0 + 180, 56), (wx0 + 350, 74)):
        ellipse(ctx, bx, wy1 - 60, r, r * 0.8)
        fill_ink(ctx, bush, lw=2.4, ink=ink)
    fence = hexc("#7F85AE") if night else hexc("#FBF6E8")
    for fx in range(wx0 + 14, wx1, 38):
        ctx.rectangle(fx, wy1 - 74, 22, 80)
        fill_ink(ctx, fence, lw=2.0, ink=ink)
    ctx.restore()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    stroke(ctx, lw=3.2, col=ink)
    line(ctx, (wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, lw=6.0, col=wood)
    line(ctx, wx0, wy0 + 200, wx1, wy0 + 200, lw=6.0, col=wood)
    # cute gingham valance curtains at top of window
    cur = hexc("#66486E") if night else hexc("#E4686A")
    ctx.move_to(wx0 - 10, wy0 - 10)
    ctx.line_to(wx1 + 10, wy0 - 10)
    ctx.line_to(wx1 + 10, wy0 + 70)
    ctx.curve_to(wx1 - 100, wy0 + 40, wx0 + 100, wy0 + 40, wx0 - 10, wy0 + 70)
    ctx.close_path()
    fill_ink(ctx, cur, lw=3.0, ink=ink)

    # left wall cabinets + counter (stops cleanly at x=255 so mousehole sits in open baseboard below!)
    ctx.rectangle(26, 220, 224, 260)
    fill_ink(ctx, cab, lw=3.2, ink=ink)
    line(ctx, 138, 220, 138, 480, lw=3.0, col=ink)
    for hx in (118, 158):
        ellipse(ctx, hx, 360, 7, 7)
        fill_ink(ctx, wood, lw=2.0, ink=ink)
    # kitchen counter under window (x=280..750)
    ctx.rectangle(270, 748, 490, 340)
    fill_ink(ctx, cab, lw=3.2, ink=ink)
    ctx.rectangle(256, 730, 518, 28)
    fill_ink(ctx, wood, lw=3.0, ink=ink)
    for dx in (430, 595):
        line(ctx, dx, 758, dx, 1088, lw=2.8, col=ink)
    for hx in (350, 512, 675):
        ellipse(ctx, hx, 845, 8, 8)
        fill_ink(ctx, cab_d, lw=2.2, ink=ink)
    # wall clock top-right-center
    ellipse(ctx, 515, 186, 36, 36)
    fill_ink(ctx, mix(wall, (1, 1, 1), 0.6), lw=3.0, ink=ink)
    line(ctx, 515, 186, 515, 162, lw=2.8, col=ink)
    line(ctx, 515, 186, 532, 192, lw=2.8, col=ink)

    # right wooden kitchen back door (can swing open to rainy night!)
    dx0, dy0, dx1, dy1 = 805, 340, 1038, 1088
    ctx.rectangle(dx0 - 12, dy0 - 12, dx1 - dx0 + 24, dy1 - dy0 + 12)
    fill_ink(ctx, mix(wood, ink, 0.2), lw=3.2, ink=ink)
    if door_open:
        ctx.save()
        ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
        ctx.clip()
        _sky(ctx, tod, dx0, dy0, dx1, dy1, rain=rain)
        ctx.restore()
        ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
        stroke(ctx, lw=3.2, col=ink)
        # opened door leaf on far right edge
        ctx.rectangle(dx1 - 24, dy0, 32, dy1 - dy0)
        fill_ink(ctx, wood, lw=3.0, ink=ink)
    else:
        ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
        fill_ink(ctx, wood, lw=3.2, ink=ink)
        ctx.save()
        ctx.rectangle(dx0 + 34, dy0 + 44, dx1 - dx0 - 68, 250)
        ctx.clip()
        _sky(ctx, tod, dx0 + 34, dy0 + 44, dx1 - 34, dy0 + 294, rain=rain)
        ctx.restore()
        ctx.rectangle(dx0 + 34, dy0 + 44, dx1 - dx0 - 68, 250)
        stroke(ctx, lw=3.0, col=ink)
        ellipse(ctx, dx0 + 30, dy0 + 410, 11, 11)
        fill_ink(ctx, hexc("#DFB848"), lw=2.4, ink=ink)

    # baseboard + ICONIC JERRY MOUSEHOLE on the left wall!
    ctx.rectangle(-10, 1020, 278, 70)
    fill_ink(ctx, wood, lw=3.0, ink=ink)
    mhx, mhy = 148, 1090
    ctx.move_to(mhx - 52, mhy)
    ctx.line_to(mhx - 52, mhy - 62)
    ctx.arc(mhx, mhy - 62, 52, math.pi, 2 * math.pi)
    ctx.line_to(mhx + 52, mhy)
    ctx.close_path()
    fill_ink(ctx, hexc("#1A141A"), lw=3.4, ink=ink)

    # perspective checkerboard kitchen floor (y=1090..1920)
    ctx.rectangle(0, 1090, W, H - 1090)
    fill_only(ctx, tile_a)
    vp = (540, 480)
    ys = [1090, 1175, 1280, 1410, 1575, 1775, H + 10]
    cols_top = [-240 + i * 195 for i in range(9)]

    def proj(x_top, y):
        return vp[0] + (x_top - vp[0]) * (y - vp[1]) / (1090 - vp[1])

    for r in range(len(ys) - 1):
        y0, y1 = ys[r], ys[r + 1]
        for c in range(len(cols_top) - 1):
            if (r + c) % 2 == 1:
                ctx.move_to(proj(cols_top[c], y0), y0)
                ctx.line_to(proj(cols_top[c + 1], y0), y0)
                ctx.line_to(proj(cols_top[c + 1], y1), y1)
                ctx.line_to(proj(cols_top[c], y1), y1)
                ctx.close_path()
                fill_only(ctx, tile_b)
    for x_top in cols_top:
        line(ctx, x_top, 1090, proj(x_top, H), H, lw=2.4, col=mix(tile_b, ink, 0.35), alpha=0.6)
    for y in ys:
        line(ctx, 0, y, W, y, lw=2.4, col=mix(tile_b, ink, 0.35), alpha=0.6)


# ===========================================================================
# 2. BEAN FLAT (Mr. Bean's cozy London flat — Big Ben outside, mail-slot door!)
# ===========================================================================
def draw_bean_flat(ctx, tod: str = "sunset"):
    night = tod == "night"
    sun = tod == "sunset"
    wall = hexc("#5B608D") if night else hexc("#ECD3A6") if sun else hexc("#F2E2BE")
    stripe = hexc("#515680") if night else hexc("#E2C593") if sun else hexc("#E7D4AB")
    wood = hexc("#4A3F58") if night else hexc("#9E6B42") if sun else hexc("#A8754A")
    floor = hexc("#5A4E5E") if night else hexc("#C69760") if sun else hexc("#D0A56E")
    ink = hexc("#1A1726") if night else INK

    ctx.rectangle(0, 0, W, 1090)
    fill_only(ctx, wall)
    for sx in range(0, W, 56):
        ctx.rectangle(sx, 0, 24, 1090)
        fill_only(ctx, stripe)
    # ceiling + crown molding
    ctx.rectangle(0, 0, W, 108)
    fill_only(ctx, mix(wall, ink, 0.14))
    ctx.rectangle(-10, 108, W + 20, 24)
    fill_ink(ctx, wood, lw=3.0, ink=ink)

    # cozy wooden shelf + framed picture on left
    ctx.rectangle(46, 280, 180, 160)
    fill_ink(ctx, wood, lw=3.0, ink=ink)
    ctx.rectangle(64, 298, 144, 124)
    fill_ink(ctx, mix(hexc("#D8E6E0"), wall, 0.5 if night else 0.0), lw=2.4, ink=ink)
    # tiny Teddy silhouette portrait in frame!
    ellipse(ctx, 136, 362, 26, 24)
    fill_ink(ctx, hexc("#623B24"), lw=2.2, ink=ink)
    for s in (-1, 1):
        ellipse(ctx, 136 + s * 22, 342, 10, 10)
        fill_ink(ctx, hexc("#623B24"), lw=2.0, ink=ink)
    # side cabinet on far left
    ctx.rectangle(36, 730, 210, 358)
    fill_ink(ctx, wood, lw=3.2, ink=ink)
    ctx.rectangle(26, 718, 230, 22)
    fill_ink(ctx, mix(wood, (1, 1, 1), 0.15), lw=2.8, ink=ink)

    # tall British sash window with Big Ben & London skyline!
    wx0, wy0, wx1, wy1 = 290, 240, 745, 810
    ctx.rectangle(wx0 - 20, wy0 - 20, wx1 - wx0 + 40, wy1 - wy0 + 40)
    fill_ink(ctx, mix(wood, (1, 1, 1), 0.2), lw=3.2, ink=ink)
    ctx.save()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    ctx.clip()
    _sky(ctx, tod, wx0, wy0, wx1, wy1)
    # London brick rooftops + Big Ben!
    bcol = hexc("#35395E") if night else hexc("#9E6254") if sun else hexc("#B0705E")
    for rx, rw, rh in ((wx0 - 10, 130, 170), (wx0 + 115, 120, 145), (wx0 + 340, 130, 160)):
        ctx.rectangle(rx, wy1 - rh, rw, rh + 10)
        fill_ink(ctx, bcol, lw=2.4, ink=ink)
        for wy in (wy1 - rh + 28, wy1 - rh + 72):
            for wx in (rx + 22, rx + rw - 50):
                ctx.rectangle(wx, wy, 24, 28)
                fill_ink(ctx, hexc("#F8DA7E") if night else mix(bcol, (1, 1, 1), 0.5), lw=1.8, ink=ink)
    # Big Ben clock tower silhouette center-right!
    bx = wx0 + 275
    tcol = hexc("#2E3156") if night else hexc("#B88B5E")
    ctx.rectangle(bx - 30, wy1 - 295, 60, 305)
    fill_ink(ctx, tcol, lw=2.6, ink=ink)
    ctx.move_to(bx - 36, wy1 - 295)
    ctx.line_to(bx, wy1 - 395)
    ctx.line_to(bx + 36, wy1 - 295)
    ctx.close_path()
    fill_ink(ctx, hexc("#2A3548") if night else hexc("#4A5C6C"), lw=2.6, ink=ink)
    ellipse(ctx, bx, wy1 - 252, 20, 20)
    fill_ink(ctx, hexc("#FFF0B0"), lw=2.0, ink=ink)
    line(ctx, bx, wy1 - 252, bx, wy1 - 265, lw=2.0, col=ink)
    line(ctx, bx, wy1 - 252, bx + 10, wy1 - 248, lw=2.0, col=ink)
    ctx.restore()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
    stroke(ctx, lw=3.2, col=ink)
    line(ctx, (wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, lw=5.0, col=wood)
    line(ctx, wx0, (wy0 + wy1) / 2, wx1, (wy0 + wy1) / 2, lw=8.0, col=wood)
    # burgundy drapes framing the window
    drape = hexc("#4C314E") if night else hexc("#8F363C")
    for sx, flip in ((wx0 - 26, 1), (wx1 + 26, -1)):
        ctx.move_to(sx, wy0 - 22)
        ctx.line_to(sx + flip * 58, wy0 - 22)
        ctx.curve_to(sx + flip * 46, wy0 + 280, sx + flip * 62, wy0 + 440, sx + flip * 52, wy1 + 36)
        ctx.line_to(sx, wy1 + 36)
        ctx.close_path()
        fill_ink(ctx, drape, lw=3.0, ink=ink)

    # right front apartment door with BRASS MAIL SLOT (for slipping his own birthday card!)
    dx0, dy0, dx1, dy1 = 815, 310, 1035, 1088
    ctx.rectangle(dx0 - 12, dy0 - 12, dx1 - dx0 + 24, dy1 - dy0 + 12)
    fill_ink(ctx, mix(wood, ink, 0.25), lw=3.2, ink=ink)
    ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
    fill_ink(ctx, mix(wood, hexc("#7A4C2C"), 0.4), lw=3.2, ink=ink)
    for py, ph in ((dy0 + 46, 220), (dy0 + 320, 320)):
        ctx.rectangle(dx0 + 32, py, dx1 - dx0 - 64, ph)
        stroke(ctx, lw=2.8, col=mix(wood, ink, 0.4))
    # brass mail slot + doorknob
    ctx.rectangle(dx0 + 58, dy0 + 420, 104, 28)
    fill_ink(ctx, hexc("#DFB848"), lw=2.6, ink=ink)
    ctx.rectangle(dx0 + 70, dy0 + 430, 80, 9)
    fill_only(ctx, hexc("#2A1F18"))
    ellipse(ctx, dx0 + 26, dy0 + 430, 12, 12)
    fill_ink(ctx, hexc("#DFB848"), lw=2.4, ink=ink)

    # baseboard + honey-oak plank floor
    ctx.rectangle(-10, 1068, W + 20, 24)
    fill_ink(ctx, wood, lw=2.8, ink=ink)
    _vgrad(ctx, 0, 1090, W, H - 1090, floor, mix(floor, ink, 0.22))
    vp = (540, 480)
    for xt in range(-180, W + 200, 130):
        xb = vp[0] + (xt - vp[0]) * (H - vp[1]) / (1090 - vp[1])
        line(ctx, xt, 1090, xb, H, lw=2.4, col=mix(floor, ink, 0.45), alpha=0.55)
    for y in (1220, 1390, 1600, 1820):
        line(ctx, 0, y, W, y, lw=2.0, col=mix(floor, ink, 0.45), alpha=0.35)


# ===========================================================================
# 3. LONDON STREET (Mr. Bean beam-of-light origin + trash bin where Teddy lies!)
# ===========================================================================
def draw_london_street(ctx, tod: str = "night"):
    night = tod == "night"
    ink = hexc("#1A1726") if night else INK
    _sky(ctx, tod, 0, 0, W, 1090)
    # brick London rowhouses across background (top ~42% stays open sky for the heavenly beam!)
    brick = hexc("#4A4468") if night else hexc("#B56D58")
    brick2 = hexc("#3F3A5C") if night else hexc("#9E5E4B")
    for rx, rw, rh, bc in ((-20, 320, 560, brick), (295, 360, 510, brick2), (650, 450, 550, brick)):
        ctx.rectangle(rx, 1090 - rh, rw, rh)
        fill_ink(ctx, bc, lw=3.2, ink=ink)
        ctx.rectangle(rx - 8, 1090 - rh - 18, rw + 16, 22)
        fill_ink(ctx, mix(bc, ink, 0.25), lw=2.8, ink=ink)
        for wy in (1090 - rh + 60, 1090 - rh + 210):
            for wx in (rx + 56, rx + rw - 130):
                ctx.rectangle(wx, wy, 70, 96)
                lit = (wx + wy) % 3 == 0
                fill_ink(ctx, hexc("#5E678E") if (night and not lit) else hexc("#F6D884") if night else hexc("#D8ECF6"),
                         lw=2.6, ink=ink)
    # iconic RED British telephone booth on the left!
    bx0, by0 = 56, 670
    ctx.rectangle(bx0, by0, 162, 420)
    fill_ink(ctx, hexc("#8E2832") if night else hexc("#CF3238"), lw=3.2, ink=ink)
    ctx.move_to(bx0 - 6, by0)
    ctx.curve_to(bx0 + 40, by0 - 34, bx0 + 122, by0 - 34, bx0 + 168, by0)
    ctx.close_path()
    fill_ink(ctx, hexc("#7A202A") if night else hexc("#B8282E"), lw=3.2, ink=ink)
    for r in range(3):
        for c in range(3):
            ctx.rectangle(bx0 + 22 + c * 42, by0 + 42 + r * 72, 32, 56)
            fill_ink(ctx, hexc("#5E7094") if night else hexc("#DCECF6"), lw=2.0, ink=ink)
    # vintage black streetlamp center-right
    lx = 690
    ctx.rectangle(lx - 10, 480, 20, 610)
    fill_ink(ctx, hexc("#2B2C38"), lw=3.0, ink=ink)
    ctx.move_to(lx - 32, 480)
    ctx.line_to(lx + 32, 480)
    ctx.line_to(lx + 24, 420)
    ctx.line_to(lx - 24, 420)
    ctx.close_path()
    fill_ink(ctx, hexc("#FFF2B2"), lw=3.0, ink=ink)
    ctx.move_to(lx - 38, 420)
    ctx.line_to(lx, 392)
    ctx.line_to(lx + 38, 420)
    ctx.close_path()
    fill_ink(ctx, hexc("#2B2C38"), lw=2.8, ink=ink)
    # warm streetlamp glow halo
    g = cairo.RadialGradient(lx, 450, 12, lx, 450, 260)
    g.add_color_stop_rgba(0, 1.0, 0.92, 0.62, 0.55 if night else 0.15)
    g.add_color_stop_rgba(1, 1.0, 0.92, 0.62, 0.0)
    ctx.set_source(g)
    ellipse(ctx, lx, 450, 260, 260)
    ctx.fill()
    # metal trash bin on the right sidewalk (where Teddy lies!)
    tx, ty = 870, 1090
    ctx.rectangle(tx - 64, ty - 165, 128, 165)
    fill_ink(ctx, hexc("#7A859E") if night else hexc("#8D98A4"), lw=3.2, ink=ink)
    for vx in (-34, 0, 34):
        line(ctx, tx + vx, ty - 150, tx + vx, ty - 14, lw=2.4, col=ink, alpha=0.5)
    ctx.rectangle(tx - 72, ty - 184, 144, 22)
    fill_ink(ctx, hexc("#98A4BC") if night else hexc("#A8B4BE"), lw=3.0, ink=ink)
    # sidewalk + curb + cobblestone road (y=1090..1920)
    ctx.rectangle(0, 1090, W, 190)
    fill_only(ctx, hexc("#6D7088") if night else hexc("#C6C0B4"))
    ctx.rectangle(-10, 1270, W + 20, 24)
    fill_ink(ctx, hexc("#52546A") if night else hexc("#A8A094"), lw=3.0, ink=ink)
    _vgrad(ctx, 0, 1294, W, H - 1294, hexc("#4A4D62") if night else hexc("#8F8C86"),
           hexc("#36394C") if night else hexc("#72706B"))
    for row in range(6):
        y = 1350 + row * 95
        line(ctx, 0, y, W, y, lw=2.0, col=ink, alpha=0.25)


# ===========================================================================
# 4. DOOM THRONE / LAB (Latverian Gothic Castle Hall — throne OR lab mode!)
# ===========================================================================
def draw_doom_throne(ctx, tod: str = "night", lab: bool = False):
    night = tod == "night"
    sun = tod == "sunset"
    stone = hexc("#525670") if night else hexc("#A49482") if sun else hexc("#9EA3AE")
    stone_d = hexc("#3F4258") if night else hexc("#827362") if sun else hexc("#7E8490")
    floor = hexc("#46495E") if night else hexc("#8E8072") if sun else hexc("#8B909A")
    carpet = hexc("#1A5934") if night else hexc("#1F6E3E")
    gold = hexc("#C9A038") if night else hexc("#E2B642")
    ink = hexc("#181622") if night else INK

    _vgrad(ctx, 0, 0, W, 1090, stone_d, stone)
    # subtle castle stone masonry lines
    for y in range(120, 1090, 96):
        line(ctx, 0, y, W, y, lw=2.0, col=ink, alpha=0.22)
        off = 70 if (y // 96) % 2 else 0
        for x in range(off, W, 160):
            line(ctx, x, y, x, y + 96, lw=2.0, col=ink, alpha=0.22)
    # tall gothic arched window in the center
    wx0, wy0, wx1, wy1 = 330, 170, 750, 820
    ctx.save()
    ctx.move_to(wx0, wy1)
    ctx.line_to(wx0, wy0 + 180)
    ctx.curve_to(wx0, wy0 + 40, 540, wy0 - 10, 540, wy0 - 10)
    ctx.curve_to(540, wy0 - 10, wx1, wy0 + 40, wx1, wy0 + 180)
    ctx.line_to(wx1, wy1)
    ctx.close_path()
    ctx.clip()
    _sky(ctx, tod, wx0, wy0 - 20, wx1, wy1)
    # snowy alpine mountain peaks visible through the castle window!
    ctx.move_to(wx0 - 10, wy1)
    ctx.line_to(wx0 + 110, wy1 - 240)
    ctx.line_to(wx0 + 230, wy1 - 120)
    ctx.line_to(wx0 + 340, wy1 - 270)
    ctx.line_to(wx1 + 20, wy1)
    ctx.close_path()
    fill_ink(ctx, hexc("#353D62") if night else hexc("#7A869E"), lw=2.6, ink=ink)
    ctx.restore()
    ctx.move_to(wx0, wy1)
    ctx.line_to(wx0, wy0 + 180)
    ctx.curve_to(wx0, wy0 + 40, 540, wy0 - 10, 540, wy0 - 10)
    ctx.curve_to(540, wy0 - 10, wx1, wy0 + 40, wx1, wy0 + 180)
    ctx.line_to(wx1, wy1)
    ctx.close_path()
    stroke(ctx, lw=8.0, col=stone_d)
    stroke(ctx, lw=3.2, col=ink)
    line(ctx, 540, wy0, 540, wy1, lw=5.0, col=stone_d)
    line(ctx, wx0, wy0 + 340, wx1, wy0 + 340, lw=5.0, col=stone_d)

    # flanking stone pillars + Latverian emerald banners (or lab bookshelves if lab=True)
    for sx in (50, 910):
        ctx.rectangle(sx, 0, 120, 1090)
        fill_ink(ctx, stone_d, lw=3.4, ink=ink)
    if not lab:
        for bx in (200, 810):
            ctx.move_to(bx - 48, 220)
            ctx.line_to(bx + 48, 220)
            ctx.line_to(bx + 48, 760)
            ctx.line_to(bx, 820)
            ctx.line_to(bx - 48, 760)
            ctx.close_path()
            fill_ink(ctx, carpet, lw=3.2, ink=ink)
            ctx.rectangle(bx - 36, 232, 72, 16)
            fill_ink(ctx, gold, lw=2.2, ink=ink)
            ellipse(ctx, bx, 460, 24, 24)
            fill_ink(ctx, gold, lw=2.6, ink=ink)
        # Doom's grand iron & stone throne in center!
        ctx.move_to(350, 1090)
        ctx.line_to(375, 590)
        ctx.line_to(430, 530)
        ctx.line_to(540, 495)
        ctx.line_to(650, 530)
        ctx.line_to(705, 590)
        ctx.line_to(730, 1090)
        ctx.close_path()
        fill_ink(ctx, hexc("#5E6676") if night else hexc("#7E8694"), lw=3.6, ink=ink)
        # armrests
        for ax in (328, 692):
            ctx.rectangle(ax, 845, 60, 245)
            fill_ink(ctx, hexc("#4A5160") if night else hexc("#68707E"), lw=3.2, ink=ink)
        # throne seat cushion
        ctx.rectangle(388, 910, 304, 180)
        fill_ink(ctx, carpet, lw=3.2, ink=ink)
    else:
        # stone lab shelves + chalkboard + circular golden dimensional portal!
        for bx in (175, 795):
            ctx.rectangle(bx, 420, 110, 540)
            fill_ink(ctx, hexc("#5A493E"), lw=3.0, ink=ink)
            for sy in (520, 660, 800):
                line(ctx, bx, sy, bx + 110, sy, lw=5.0, col=ink)
                ellipse(ctx, bx + 36, sy - 22, 16, 20)
                fill_ink(ctx, hexc("#68D88E"), lw=2.2, ink=ink)
                ctx.rectangle(bx + 68, sy - 42, 24, 42)
                fill_ink(ctx, hexc("#C8A872"), lw=2.2, ink=ink)
        # glowing dimensional portal ring center-back (shattered when night!)
        px, py, pr = 540, 865, 195
        if not night:
            ellipse(ctx, px, py, pr, pr)
            fill_ink(ctx, hexc("#D9A844"), lw=4.0, ink=ink)
            ellipse(ctx, px, py, pr - 28, pr - 28)
            fill_ink(ctx, hexc("#7CC8EE"), lw=3.2, ink=ink)
            ellipse(ctx, px, py, pr - 64, pr - 64)
            fill_only(ctx, hexc("#C2ECFF"), 0.85)
        else:
            # broken darkened portal arch pieces flanking both sides cleanly after explosion!
            for a0, a1 in ((2.4, 3.45), (-0.35, 0.75)):
                ctx.new_sub_path()
                ctx.arc(px, py, pr - 12, a0, a1)
                stroke(ctx, lw=24, col=hexc("#685A4A"))
                ctx.new_sub_path()
                ctx.arc(px, py, pr - 12, a0, a1)
                stroke(ctx, lw=3.2, col=ink)

    # perspective castle flagstone floor + emerald carpet runner
    _vgrad(ctx, 0, 1090, W, H - 1090, floor, mix(floor, ink, 0.3))
    vp = (540, 480)
    if not lab:
        xl_b = vp[0] + (360 - vp[0]) * (H - vp[1]) / (1090 - vp[1])
        xr_b = vp[0] + (720 - vp[0]) * (H - vp[1]) / (1090 - vp[1])
        ctx.move_to(360, 1090)
        ctx.line_to(720, 1090)
        ctx.line_to(xr_b, H)
        ctx.line_to(xl_b, H)
        ctx.close_path()
        fill_ink(ctx, carpet, lw=3.0, ink=ink)
        for off in (24, -24):
            xt = (360 if off > 0 else 720) + off
            xb = vp[0] + (xt - vp[0]) * (H - vp[1]) / (1090 - vp[1])
            line(ctx, xt, 1090, xb, H, lw=6.0, col=gold)
    for y in (1250, 1460, 1710):
        line(ctx, 0, y, W, y, lw=2.2, col=ink, alpha=0.28)


# ===========================================================================
# 5. LATVERIA SNOW (Snowy alpine village / mountain forge for Dr. Doom!)
# ===========================================================================
def draw_latveria_snow(ctx, tod: str = "day", forge: bool = False):
    night = tod == "night"
    sun = tod == "sunset"
    ink = hexc("#1A1826") if night else INK
    _sky(ctx, tod, 0, 0, W, 1090)
    # distant jagged snowy alpine peaks
    m_col = hexc("#4A557D") if night else hexc("#9EA8C4") if sun else hexc("#A8BCD4")
    snow = hexc("#C2CEE2") if night else hexc("#FAF0E0") if sun else hexc("#F6FAFE")
    ctx.move_to(-20, 1090)
    ctx.line_to(140, 460)
    ctx.line_to(340, 690)
    ctx.line_to(560, 390)
    ctx.line_to(820, 670)
    ctx.line_to(980, 470)
    ctx.line_to(W + 20, 1090)
    ctx.close_path()
    fill_ink(ctx, m_col, lw=3.2, ink=ink)
    # snow caps on mountain peaks
    for px, py in ((140, 460), (560, 390), (980, 470)):
        ctx.move_to(px, py)
        ctx.line_to(px - 68, py + 145)
        ctx.line_to(px - 18, py + 118)
        ctx.line_to(px + 20, py + 148)
        ctx.line_to(px + 72, py + 140)
        ctx.close_path()
        fill_only(ctx, snow, 0.85)
    # tiny castle silhouette on center peak (when village view)
    if not forge:
        ctx.rectangle(534, 344, 52, 52)
        fill_ink(ctx, hexc("#353954") if night else hexc("#5B6478"), lw=2.2, ink=ink)
        for tx in (530, 578):
            ctx.rectangle(tx, 322, 14, 72)
            fill_ink(ctx, hexc("#353954") if night else hexc("#5B6478"), lw=2.0, ink=ink)
        # cozy snow-capped Latverian cottages + snow pine trees
        cott = hexc("#5A5068") if night else hexc("#D8B894")
        roof = hexc("#484866") if night else hexc("#8F4F42")
        for hx, hw, hh in ((-10, 290, 320), (800, 300, 340)):
            ctx.rectangle(hx, 1090 - hh, hw, hh)
            fill_ink(ctx, cott, lw=3.2, ink=ink)
            ctx.move_to(hx - 24, 1090 - hh)
            ctx.line_to(hx + hw / 2, 1090 - hh - 135)
            ctx.line_to(hx + hw + 24, 1090 - hh)
            ctx.close_path()
            fill_ink(ctx, roof, lw=3.2, ink=ink)
            # thick snow blanket on roof!
            ctx.move_to(hx - 22, 1090 - hh)
            ctx.line_to(hx + hw / 2, 1090 - hh - 138)
            ctx.line_to(hx + hw + 22, 1090 - hh)
            ctx.line_to(hx + hw + 10, 1090 - hh + 20)
            ctx.line_to(hx + hw / 2, 1090 - hh - 98)
            ctx.line_to(hx - 10, 1090 - hh + 20)
            ctx.close_path()
            fill_ink(ctx, snow, lw=2.6, ink=ink)
            # glowing warm cottage window
            ctx.rectangle(hx + hw * 0.34, 1090 - hh + 84, 78, 86)
            fill_ink(ctx, hexc("#F8D476"), lw=2.8, ink=ink)
            line(ctx, hx + hw * 0.34 + 39, 1090 - hh + 84, hx + hw * 0.34 + 39, 1090 - hh + 170, lw=2.4, col=ink)
    else:
        # rocky stone forge shelter backdrop on mountain summit
        ctx.move_to(80, 1090)
        ctx.line_to(130, 620)
        ctx.line_to(950, 620)
        ctx.line_to(1000, 1090)
        ctx.close_path()
        fill_ink(ctx, hexc("#4A4A5A"), lw=3.6, ink=ink)
        # warm forge glow on stone wall
        g = cairo.RadialGradient(540, 960, 40, 540, 960, 460)
        g.add_color_stop_rgba(0, 1.0, 0.45, 0.14, 0.55)
        g.add_color_stop_rgba(1, 1.0, 0.35, 0.1, 0.0)
        ctx.set_source(g)
        ctx.rectangle(80, 620, 920, 470)
        ctx.fill()
    # snow-laden pine trees in midground
    pine = hexc("#264446") if night else hexc("#3E6E52")
    for px, py, s in ((340, 1085, 0.9), (735, 1085, 0.95)):
        if forge:
            continue
        for tier in range(3):
            tw = (88 - tier * 18) * s
            ty = py - (55 + tier * 68) * s
            ctx.move_to(px, ty - 85 * s)
            ctx.line_to(px + tw, ty)
            ctx.line_to(px - tw, ty)
            ctx.close_path()
            fill_ink(ctx, pine, lw=2.6, ink=ink)
    # deep snow ground (y=1090..1920)
    _vgrad(ctx, 0, 1090, W, H - 1090, snow, mix(snow, hexc("#889EB8"), 0.25))
    # soft snowdrift curves
    ctx.move_to(0, 1140)
    ctx.curve_to(300, 1095, 760, 1170, W, 1120)
    stroke(ctx, lw=3.0, col=mix(snow, hexc("#6E82A0"), 0.45), alpha=0.55)


# ===========================================================================
# 6. DOOM WASTELAND (stormy crimson/purple sky + castle + shattered Iron Man helmets!)
# ===========================================================================
def draw_doom_wasteland(ctx, tod: str = "night", mood: str = "storm"):
    from cast.dr_doom import draw_iron_helmet
    ink = hexc("#181422")
    if mood == "crimson":
        _vgrad(ctx, 0, 0, W, 1090, hexc("#763654"), hexc("#B55B6A"))
    elif mood == "emerald":
        # Luminous emerald-teal storm sky (high-contrast cel look matching Naman's Doom hook!)
        _vgrad(ctx, 0, 0, W, 1090, hexc("#165A58"), hexc("#46AD8E"))
    elif mood == "violet":
        # Electric storm-violet sky for the dramatic unmask reveal!
        _vgrad(ctx, 0, 0, W, 1090, hexc("#3F2E72"), hexc("#7E62B4"))
    else:
        _vgrad(ctx, 0, 0, W, 1090, hexc("#1F3042"), hexc("#395E68"))
    # billowing storm clouds on vibrant moods
    if mood in ("emerald", "violet"):
        cc = hexc("#2B8072") if mood == "emerald" else hexc("#5B4490")
        for cx, cy, rx, ry in ((140, 260, 220, 72), (560, 210, 280, 80), (940, 290, 230, 74),
                               (320, 460, 260, 66), (780, 490, 250, 68)):
            ellipse(ctx, cx, cy, rx, ry)
            fill_only(ctx, cc, 0.45)
    # eerie glowing moon (extra halo on emerald/violet!)
    mx_m, my_m = (150, 880) if mood in ("emerald", "violet") else (210, 420)
    if mood in ("emerald", "violet"):
        g = cairo.RadialGradient(mx_m, my_m, 40, mx_m, my_m, 260)
        g.add_color_stop_rgba(0, 1.0, 0.96, 0.78, 0.55)
        g.add_color_stop_rgba(1, 1.0, 0.96, 0.78, 0.0)
        ctx.set_source(g)
        ctx.arc(mx_m, my_m, 260, 0, 2 * math.pi)
        ctx.fill()
    ellipse(ctx, mx_m, my_m, 88 if mood in ("emerald", "violet") else 62,
            88 if mood in ("emerald", "violet") else 62)
    fill_only(ctx, hexc("#FFF6D6"), 0.96)
    if mood == "crimson":
        ellipse(ctx, 232, 408, 52, 52)
        fill_only(ctx, hexc("#8D445E"))
    # distant dark gothic castle silhouette on the right
    ccol = (hexc("#2A243A") if mood == "crimson"
            else hexc("#1D4A50") if mood == "emerald"
            else hexc("#2D2450") if mood == "violet"
            else hexc("#223244"))
    ctx.move_to(-20, 1090)
    ctx.line_to(160, 760)
    ctx.line_to(380, 920)
    ctx.line_to(620, 680)
    ctx.line_to(900, 790)
    ctx.line_to(W + 20, 700)
    ctx.line_to(W + 20, 1090)
    ctx.close_path()
    fill_ink(ctx, ccol, lw=3.0, ink=ink)
    # castle spires
    for sx, sy, sw, sh in ((690, 600, 56, 240), (770, 520, 68, 320), (860, 610, 54, 230)):
        ctx.rectangle(sx, sy, sw, sh)
        fill_ink(ctx, ccol, lw=2.8, ink=ink)
        ctx.move_to(sx - 10, sy)
        ctx.line_to(sx + sw / 2, sy - 76)
        ctx.line_to(sx + sw + 10, sy)
        ctx.close_path()
        fill_ink(ctx, ccol, lw=2.8, ink=ink)
        for wy in (sy + 48, sy + 108):
            ctx.rectangle(sx + sw * 0.35, wy, sw * 0.3, 28)
            fill_only(ctx, hexc("#FFE070"), 0.92)
    # desolate cratered ground
    g0 = (hexc("#6B3A42") if mood == "crimson"
          else hexc("#3E4A4C") if mood == "emerald"
          else hexc("#4A3E5E") if mood == "violet"
          else hexc("#46424A"))
    g1 = (hexc("#4A262E") if mood == "crimson"
          else hexc("#283034") if mood == "emerald"
          else hexc("#2F2640") if mood == "violet"
          else hexc("#2F2B34"))
    _vgrad(ctx, 0, 1090, W, H - 1090, g0, g1)
    # carpet of shattered red-and-gold Iron Man helmets along the floor!
    if mood in ("emerald", "violet"):
        helmets = [
            (70, 1490, 1.25, -24), (195, 1515, 1.32, 18), (335, 1485, 1.18, -14), (470, 1525, 1.22, 12),
            (610, 1520, 1.20, -18), (745, 1490, 1.28, 26), (885, 1518, 1.32, -22), (1010, 1488, 1.22, 15),
            (40, 1620, 1.42, 32), (175, 1645, 1.48, -28), (325, 1615, 1.38, 20), (475, 1655, 1.45, -16),
            (625, 1640, 1.40, 24), (775, 1620, 1.46, -20), (925, 1645, 1.42, 16), (1045, 1610, 1.35, -30),
            (110, 1775, 1.58, -18), (275, 1790, 1.62, 26), (455, 1775, 1.55, -24), (635, 1795, 1.60, 18),
            (815, 1775, 1.58, -14), (975, 1785, 1.55, 28),
        ]
    else:
        helmets = [
            (95, 1480, 1.05, -24), (220, 1525, 1.15, 18), (345, 1468, 0.95, -14),
            (730, 1472, 1.0, 26), (860, 1525, 1.18, -22), (985, 1478, 1.05, 15),
            (140, 1615, 1.25, 32), (310, 1640, 1.2, -28), (775, 1635, 1.22, 22), (935, 1605, 1.2, -16),
        ]
    for hx, hy, hs, hrot in helmets:
        ctx.save()
        ctx.translate(hx, hy)
        draw_iron_helmet(ctx, hs, hrot)
        ctx.restore()


# ===========================================================================
# 7. DOOM MIRRORS (Hall of Mirrors reflecting Tony's face -> CRACKED when punched!)
# ===========================================================================
def draw_doom_mirrors(ctx, tod: str = "night", cracked: bool = False):
    ink = hexc("#181424")
    _vgrad(ctx, 0, 0, W, 1090, hexc("#352E5A"), hexc("#4D4278"))
    # checkered purple palace floor
    _vgrad(ctx, 0, 1090, W, H - 1090, hexc("#463E68"), hexc("#2F284A"))
    for y in (1220, 1390, 1610, 1840):
        line(ctx, 0, y, W, y, lw=2.4, col=ink, alpha=0.35)
    # 3 tall golden arched mirrors showing unmasked Tony/Doom reflections!
    for i, mx in enumerate((195, 540, 885)):
        mw, my0, my1 = 230, 320, 1085
        ctx.move_to(mx - mw / 2, my1)
        ctx.line_to(mx - mw / 2, my0 + 115)
        ctx.arc(mx, my0 + 115, mw / 2, math.pi, 2 * math.pi)
        ctx.line_to(mx + mw / 2, my1)
        ctx.close_path()
        fill_ink(ctx, hexc("#DFB23B"), lw=3.6, ink=ink)
        ctx.save()
        ctx.move_to(mx - mw / 2 + 18, my1 - 12)
        ctx.line_to(mx - mw / 2 + 18, my0 + 115)
        ctx.arc(mx, my0 + 115, mw / 2 - 18, math.pi, 2 * math.pi)
        ctx.line_to(mx + mw / 2 - 18, my1 - 12)
        ctx.close_path()
        ctx.clip()
        _vgrad(ctx, mx - mw / 2, my0, mw, my1 - my0, hexc("#6E88A8"), hexc("#4F6584"))
        # eerie reflection silhouette of hooded unmasked Tony/Doom inside every mirror!
        ellipse(ctx, mx, 620, 56, 70)
        fill_ink(ctx, hexc("#1F6E3E"), lw=2.6, ink=ink)
        ellipse(ctx, mx, 626, 40, 48)
        fill_ink(ctx, hexc("#E8C4A4"), lw=2.2, ink=ink)
        # reflection goatee + eyes
        ellipse(ctx, mx, 654, 24, 16)
        fill_only(ctx, hexc("#3A251B"))
        for s in (-1, 1):
            ellipse(ctx, mx + s * 15, 622, 6, 8)
            fill_only(ctx, (1, 1, 1))
            ellipse(ctx, mx + s * 15, 622, 3, 4)
            fill_only(ctx, ink)
        ctx.rectangle(mx - 48, 690, 96, 390)
        fill_ink(ctx, hexc("#1F6E3E"), lw=2.6, ink=ink)
        # diagonal glass sheen
        line(ctx, mx - 80, my0 + 220, mx + 70, my0 + 80, lw=14, col=(1, 1, 1), alpha=0.18)
        # spiderweb SHATTER on center mirror when Doom punches it!
        if cracked and i == 1:
            cx, cy = mx + 10, 680
            for ang in (0.2, 0.9, 1.7, 2.5, 3.3, 4.1, 5.0, 5.7):
                line(ctx, cx, cy, cx + math.cos(ang) * 145, cy + math.sin(ang) * 145, lw=3.2, col=(1, 1, 1), alpha=0.9)
                line(ctx, cx, cy, cx + math.cos(ang) * 145, cy + math.sin(ang) * 145, lw=1.6, col=ink, alpha=0.8)
            ellipse(ctx, cx, cy, 42, 42)
            stroke(ctx, lw=2.4, col=(1, 1, 1), alpha=0.8)
        ctx.restore()


# ===========================================================================
# 8. TONY'S CABIN (Warm golden log cabin inside + signature RAINY WINDOW outside!)
# ===========================================================================
def draw_tony_cabin(ctx, tod: str = "sunset", outside_rain: bool = False, door_open: bool = False):
    night = tod == "night"
    ink = hexc("#1A1624") if night else INK
    if outside_rain:
        # SIGNATURE WARM-VS-COLD SHOT: dark rainy exterior left + glowing golden cabin window right!
        _vgrad(ctx, 0, 0, W, 1090, hexc("#18244A"), hexc("#283966"))
        # dark wet log cabin wall covering right 68% of background
        ctx.rectangle(350, 290, 740, 800)
        fill_ink(ctx, hexc("#4A3A36"), lw=3.4, ink=ink)
        for ly in range(340, 1090, 64):
            line(ctx, 350, ly, W, ly, lw=2.6, col=ink, alpha=0.45)
        # pitched wooden cabin roof overhang
        ctx.move_to(300, 310)
        ctx.line_to(720, 140)
        ctx.line_to(W + 40, 290)
        ctx.close_path()
        fill_ink(ctx, hexc("#352A2C"), lw=3.6, ink=ink)
        # WARM GOLDEN GLOWING WINDOW showing Tony & his laughing little daughter inside!!
        wx0, wy0, wx1, wy1 = 560, 530, 995, 920
        # soft golden light spilling out of the window onto the rainy cabin wall!
        g = cairo.RadialGradient((wx0 + wx1) / 2, (wy0 + wy1) / 2, 60, (wx0 + wx1) / 2, (wy0 + wy1) / 2, 460)
        g.add_color_stop_rgba(0, 1.0, 0.80, 0.36, 0.58)
        g.add_color_stop_rgba(1, 1.0, 0.72, 0.28, 0.0)
        ctx.set_source(g)
        ctx.rectangle(260, 260, 820, 960)
        ctx.fill()
        ctx.rectangle(wx0 - 16, wy0 - 16, wx1 - wx0 + 32, wy1 - wy0 + 32)
        fill_ink(ctx, hexc("#5E422E"), lw=3.4, ink=ink)
        ctx.save()
        ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
        ctx.clip()
        _vgrad(ctx, wx0, wy0, wx1 - wx0, wy1 - wy0, hexc("#FCE096"), hexc("#F4B858"))
        # warm cozy Tony & Morgan inside the window, hugging and laughing!
        # Tony (left inside window)
        ctx.rectangle(625, 760, 92, 170)
        fill_ink(ctx, hexc("#C83432"), lw=2.8, ink=ink)
        ellipse(ctx, 671, 696, 46, 52)
        fill_ink(ctx, hexc("#F4CFAF"), lw=2.8, ink=ink)
        ctx.arc(671, 686, 46, math.pi, 2 * math.pi)
        fill_only(ctx, hexc("#3A251B"))
        ellipse(ctx, 671, 728, 24, 14)
        fill_only(ctx, hexc("#3A251B"))
        ctx.move_to(656, 722)
        ctx.curve_to(666, 736, 676, 736, 686, 722)
        stroke(ctx, lw=2.6, col=(1, 1, 1))
        for s in (-1, 1):
            ctx.move_to(671 + s * 16 - 9, 692)
            ctx.curve_to(671 + s * 16, 680, 671 + s * 16, 680, 671 + s * 16 + 9, 692)
            stroke(ctx, lw=3.0, col=ink)
        # Morgan (right inside window, smiling wide in pink!)
        ctx.rectangle(800, 810, 74, 120)
        fill_ink(ctx, hexc("#F2A6C0"), lw=2.6, ink=ink)
        ellipse(ctx, 837, 762, 38, 38)
        fill_ink(ctx, hexc("#F8D8C0"), lw=2.6, ink=ink)
        ctx.arc(837, 754, 38, math.pi, 2 * math.pi)
        fill_only(ctx, hexc("#6E3E26"))
        for s in (-1, 1):
            ctx.move_to(837 + s * 14 - 7, 760)
            ctx.curve_to(837 + s * 14, 750, 837 + s * 14, 750, 837 + s * 14 + 7, 760)
            stroke(ctx, lw=2.8, col=ink)
        ctx.move_to(824, 778)
        ctx.curve_to(837, 792, 837, 792, 850, 778)
        stroke(ctx, lw=2.8, col=ink)
        ctx.restore()
        ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0)
        stroke(ctx, lw=3.4, col=ink)
        line(ctx, (wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, lw=8.0, col=hexc("#5E422E"))
        line(ctx, wx0, (wy0 + wy1) / 2, wx1, (wy0 + wy1) / 2, lw=8.0, col=hexc("#5E422E"))
        # dark wet muddy yard ground with warm window reflection pool
        _vgrad(ctx, 0, 1090, W, H - 1090, hexc("#2A344E"), hexc("#1A2034"))
        ctx.move_to(560, 1090)
        ctx.line_to(995, 1090)
        ctx.line_to(1080, 1650)
        ctx.line_to(480, 1650)
        ctx.close_path()
        g2 = cairo.LinearGradient(0, 1090, 0, 1650)
        g2.add_color_stop_rgba(0, 1.0, 0.80, 0.36, 0.28)
        g2.add_color_stop_rgba(1, 1.0, 0.80, 0.36, 0.0)
        ctx.set_source(g2)
        ctx.fill()
        return

    # INSIDE TONY'S LOG CABIN (warm glowing sunset OR moonlit night!)
    log = hexc("#6E564E") if night else hexc("#D89E5E")
    log2 = hexc("#5E4842") if night else hexc("#C68948")
    floor = hexc("#524242") if night else hexc("#B67B42")
    _vgrad(ctx, 0, 0, W, 1090, log, log2)
    for ly in range(70, 1090, 72):
        line(ctx, 0, ly, W, ly, lw=3.0, col=ink, alpha=0.32)
    # framed mountain art on left wall
    ctx.rectangle(68, 260, 220, 175)
    fill_ink(ctx, hexc("#8C5832"), lw=3.2, ink=ink)
    ctx.rectangle(86, 278, 184, 139)
    fill_ink(ctx, hexc("#8AC2E4") if not night else hexc("#3D4E78"), lw=2.4, ink=ink)
    ctx.move_to(86, 417)
    ctx.line_to(146, 332)
    ctx.line_to(196, 378)
    ctx.line_to(240, 326)
    ctx.line_to(270, 417)
    ctx.close_path()
    fill_ink(ctx, hexc("#5E8C62") if not night else hexc("#2C4646"), lw=2.2, ink=ink)
    # cozy stone fireplace center-left
    ctx.rectangle(340, 440, 360, 650)
    fill_ink(ctx, hexc("#7A706C") if night else hexc("#C4B29E"), lw=3.4, ink=ink)
    ctx.rectangle(316, 650, 408, 36)
    fill_ink(ctx, hexc("#6E482C"), lw=3.2, ink=ink)
    # hearth opening + crackling golden fire (dim ember glow at night!)
    ctx.move_to(410, 1090)
    ctx.line_to(410, 820)
    ctx.arc(520, 820, 110, math.pi, 2 * math.pi)
    ctx.line_to(630, 1090)
    ctx.close_path()
    fill_ink(ctx, hexc("#2B1F22"), lw=3.2, ink=ink)
    fscale = 0.55 if night else 1.0
    ctx.move_to(520, 1070 - 190 * fscale)
    ctx.curve_to(580, 1020, 590, 1080, 520, 1085)
    ctx.curve_to(450, 1080, 460, 1020, 520, 1070 - 190 * fscale)
    ctx.close_path()
    fill_only(ctx, hexc("#F6842C"), 0.92)
    ellipse(ctx, 520, 1045, 36 * fscale, 48 * fscale)
    fill_only(ctx, hexc("#FFE066"), 0.9)
    # wooden cabin front door on right (opens onto pouring blue night rain when Doom kicks it!)
    dx0, dy0, dx1, dy1 = 790, 330, 1030, 1088
    ctx.rectangle(dx0 - 12, dy0 - 12, dx1 - dx0 + 24, dy1 - dy0 + 12)
    fill_ink(ctx, hexc("#5A3A24"), lw=3.2, ink=ink)
    if door_open:
        ctx.save()
        ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
        ctx.clip()
        _sky(ctx, "night", dx0, dy0, dx1, dy1, rain=True)
        ctx.restore()
        ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
        stroke(ctx, lw=3.2, col=ink)
        ctx.rectangle(dx1 - 24, dy0, 30, dy1 - dy0)
        fill_ink(ctx, hexc("#7A4E2E"), lw=3.0, ink=ink)
    else:
        ctx.rectangle(dx0, dy0, dx1 - dx0, dy1 - dy0)
        fill_ink(ctx, hexc("#7A4E2E") if not night else hexc("#4A362C"), lw=3.2, ink=ink)
        ellipse(ctx, dx0 + 28, dy0 + 410, 11, 11)
        fill_ink(ctx, hexc("#DFB848"), lw=2.2, ink=ink)
    # wood floor + cozy colorful braided circular cabin rug!
    _vgrad(ctx, 0, 1090, W, H - 1090, floor, mix(floor, ink, 0.25))
    ellipse(ctx, 450, 1455, 290, 88)
    fill_ink(ctx, hexc("#C84A4C") if not night else hexc("#6E323C"), lw=3.0, ink=ink)
    ellipse(ctx, 450, 1455, 200, 58)
    fill_ink(ctx, hexc("#F2C24A") if not night else hexc("#8E723C"), lw=2.6, ink=ink)


EXTRA_SETS = {
    "kitchen": draw_kitchen,
    "bean_flat": draw_bean_flat,
    "london_street": draw_london_street,
    "doom_throne": draw_doom_throne,
    "latveria_snow": draw_latveria_snow,
    "doom_wasteland": draw_doom_wasteland,
    "doom_mirrors": draw_doom_mirrors,
    "tony_cabin": draw_tony_cabin,
}


# ---------------------------------------------------------------------------
# matching blurred foreground props per set (never changes "room"!)
# ---------------------------------------------------------------------------
def render_extra_foreground(set_name: str, tod: str = "day") -> Image.Image:
    night = tod == "night"
    ink = hexc("#1A1726") if night else INK
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    if set_name == "kitchen":
        # blurred cookie jar bottom-left + kitchen canister bottom-right
        ctx.rectangle(-20, 1740, 175, 220)
        fill_ink(ctx, hexc("#6A4050") if night else hexc("#D85B5B"), lw=4, ink=ink)
        ctx.rectangle(910, 1780, 200, 180)
        fill_ink(ctx, hexc("#486470") if night else hexc("#8AC8AA"), lw=4, ink=ink)
    elif set_name == "bean_flat":
        # cozy dark tweed armchair corner left + vintage book stack right
        ellipse(ctx, 40, 1880, 165, 130)
        fill_ink(ctx, hexc("#3D3448") if night else hexc("#7A5236"), lw=4, ink=ink)
        for i, c in enumerate(("#7A3838", "#3E6B48")):
            ctx.rectangle(900 + i * 10, 1840 - i * 48, 220, 48)
            fill_ink(ctx, hexc(c), lw=4, ink=ink)
    elif set_name == "london_street":
        # iron railing posts at bottom corners
        for bx in (20, 960):
            ctx.rectangle(bx, 1740, 100, 220)
            fill_ink(ctx, hexc("#282A36"), lw=4, ink=ink)
    elif set_name in ("doom_throne", "doom_wasteland", "doom_mirrors"):
        # dark gothic stone pillar bases
        for bx in (-30, 940):
            ctx.rectangle(bx, 1720, 170, 240)
            fill_ink(ctx, hexc("#2E3142"), lw=4, ink=ink)
    elif set_name == "tony_cabin":
        # warm cabin wooden beam / stool corner
        for bx in (-30, 940):
            ctx.rectangle(bx, 1750, 165, 210)
            fill_ink(ctx, hexc("#4A3426") if night else hexc("#7A4E2E"), lw=4, ink=ink)
    elif set_name == "latveria_snow":
        # snow-dusted pine boughs bottom corners
        pine = hexc("#1F3B3E") if night else hexc("#325D44")
        for sx, dx in ((40, 1), (1040, -1)):
            for k in range(3):
                ellipse(ctx, sx + dx * (30 + k * 45), 1860 - k * 25, 110, 38, rot=dx * (-0.3 + k * 0.15))
                fill_ink(ctx, pine, lw=4, ink=ink)
    surf.flush()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, W, 4)
    rgba = np.concatenate([a[:, :, [2, 1, 0]], a[:, :, 3:4]], axis=2).copy()
    al = rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgba[:, :, :3] = np.clip(rgba[:, :, :3].astype(np.float32) / np.maximum(al, 1e-3), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(9))
