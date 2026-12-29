#!/usr/bin/env python3
"""
engine/sets_doraemon_park.py — Iconic Japanese neighborhood empty lot ("Akichi" park) for Doraemon.

Features:
  * 3 stacked grey concrete drainage pipes (dokkan) on the left/midground
  * Wooden perimeter fence + low concrete curb + Japanese neighborhood houses, utility pole & trees behind
  * Open dirt/grass lot ground from y=1090..1920
  * Supports tod="day", tod="sunset", tod="night", and rain=True (moody blue-slate rainy afternoon with puddles!)
  * Matching blurred foreground grass/weed tufts at bottom corners registered via register_set()
"""
from __future__ import annotations

import math
import random
from typing import Dict, Tuple

import numpy as np
from PIL import Image, ImageFilter

from toon_rig import INK, cairo, ellipse, fill_ink, fill_only, hexc, line, mix, stroke
from toon_sets import H, W, register_set


def _vgrad(ctx, x, y, w, h, c0, c1):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *c0)
    g.add_color_stop_rgb(1, *c1)
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()


def _park_palette(tod: str, rain: bool) -> Dict[str, Tuple[float, float, float]]:
    if rain:
        deep = tod == "night"
        return dict(
            sky0=hexc("#2D3D5C") if deep else hexc("#465D7E"),
            sky1=hexc("#5A7192") if deep else hexc("#7F98B6"),
            cloud=hexc("#3B4D6C") if deep else hexc("#5B708E"),
            cloud_hi=hexc("#687E9D") if deep else hexc("#92AAC6"),
            house=hexc("#8D9AAE") if deep else hexc("#B4C0CE"),
            house_d=hexc("#6E7C92") if deep else hexc("#92A0B2"),
            roof1=hexc("#5E4B5A") if deep else hexc("#7E5B5A"),
            roof2=hexc("#465A76") if deep else hexc("#5A7190"),
            win_lit=hexc("#F7DC8C"),
            win_dark=hexc("#4D6282"),
            tree=hexc("#3C625B") if deep else hexc("#4C7968"),
            tree_hi=hexc("#537E72") if deep else hexc("#679882"),
            fence=hexc("#6F6466") if deep else hexc("#877874"),
            fence_d=hexc("#554B50") if deep else hexc("#6B5D5A"),
            curb=hexc("#788394") if deep else hexc("#949FAE"),
            pipe=hexc("#8894A4") if deep else hexc("#9CA8B6"),
            pipe_hi=hexc("#A8B6C6") if deep else hexc("#BDC9D6"),
            pipe_d=hexc("#5C6778") if deep else hexc("#6E7A8B"),
            pipe_in=hexc("#2A3242"),
            dirt0=hexc("#646F80") if deep else hexc("#7C8492"),
            dirt1=hexc("#495364") if deep else hexc("#5C6575"),
            grass=hexc("#3F6A58") if deep else hexc("#528065"),
            grass_hi=hexc("#588870") if deep else hexc("#6FA080"),
            puddle=hexc("#7A94B6") if deep else hexc("#94AFCF"),
            puddle_rim=hexc("#424C5C"),
            pole=hexc("#4B4F62"),
            ink=hexc("#1E202E"),
        )
    if tod == "sunset":
        return dict(
            sky0=hexc("#DC6E4E"),
            sky1=hexc("#FCD990"),
            cloud=hexc("#F8BE84"),
            cloud_hi=hexc("#FFF0C4"),
            house=hexc("#F6DFB8"),
            house_d=hexc("#DEC096"),
            roof1=hexc("#AE4F3A"),
            roof2=hexc("#7C687E"),
            win_lit=hexc("#FFE596"),
            win_dark=hexc("#C4947C"),
            tree=hexc("#7B9240"),
            tree_hi=hexc("#A8B652"),
            fence=hexc("#B77B46"),
            fence_d=hexc("#8C572C"),
            curb=hexc("#C8B49A"),
            pipe=hexc("#C2B5A6"),
            pipe_hi=hexc("#E2D4C0"),
            pipe_d=hexc("#8F8074"),
            pipe_in=hexc("#473C3A"),
            dirt0=hexc("#E2B67C"),
            dirt1=hexc("#C69259"),
            grass=hexc("#7F9B3E"),
            grass_hi=hexc("#A8BC54"),
            puddle=hexc("#E8B87E"),
            puddle_rim=hexc("#A87444"),
            pole=hexc("#785C4E"),
            ink=INK,
        )
    if tod == "night":
        return dict(
            sky0=hexc("#192658"),
            sky1=hexc("#3B508E"),
            cloud=hexc("#2B3D74"),
            cloud_hi=hexc("#4A609A"),
            house=hexc("#5A6696"),
            house_d=hexc("#45507C"),
            roof1=hexc("#3F426E"),
            roof2=hexc("#37446C"),
            win_lit=hexc("#FFE596"),
            win_dark=hexc("#2F3B66"),
            tree=hexc("#325254"),
            tree_hi=hexc("#446C6A"),
            fence=hexc("#685A76"),
            fence_d=hexc("#4A3F5A"),
            curb=hexc("#667090"),
            pipe=hexc("#7B85A2"),
            pipe_hi=hexc("#98A4C2"),
            pipe_d=hexc("#525B78"),
            pipe_in=hexc("#232840"),
            dirt0=hexc("#6D748C"),
            dirt1=hexc("#505872"),
            grass=hexc("#3A5C56"),
            grass_hi=hexc("#4E786E"),
            puddle=hexc("#5A70A2"),
            puddle_rim=hexc("#3C445C"),
            pole=hexc("#3D3B56"),
            ink=hexc("#1C1A2C"),
        )
    # bright sunny daytime Akichi park!
    return dict(
        sky0=hexc("#5FB2EA"),
        sky1=hexc("#D6F0FC"),
        cloud=(1.0, 1.0, 1.0),
        cloud_hi=(1.0, 1.0, 1.0),
        house=hexc("#FBF6EA"),
        house_d=hexc("#E6DEC8"),
        roof1=hexc("#CA634B"),
        roof2=hexc("#6F8DB0"),
        win_lit=hexc("#BCE4FA"),
        win_dark=hexc("#8EC5E8"),
        tree=hexc("#5EB852"),
        tree_hi=hexc("#88D46A"),
        fence=hexc("#C48D56"),
        fence_d=hexc("#966334"),
        curb=hexc("#C6C9CE"),
        pipe=hexc("#B8BFC6"),
        pipe_hi=hexc("#DCE2E8"),
        pipe_d=hexc("#858E98"),
        pipe_in=hexc("#444B56"),
        dirt0=hexc("#E7CD9D"),
        dirt1=hexc("#D1AF79"),
        grass=hexc("#62B84C"),
        grass_hi=hexc("#8CD464"),
        puddle=hexc("#9CCAF0"),
        puddle_rim=hexc("#B4905D"),
        pole=hexc("#8C7A6B"),
        ink=INK,
    )


def _draw_cloud(ctx, cx, cy, s, col, hi, alpha=0.92):
    for dx, dy, rx, ry in ((-56, 12, 46, 30), (-12, -12, 58, 40), (42, -4, 48, 34), (72, 14, 38, 26), (10, 18, 66, 28)):
        ellipse(ctx, cx + dx * s, cy + dy * s, rx * s, ry * s)
        fill_only(ctx, col, alpha)
    for dx, dy, rx, ry in ((-14, -18, 42, 24), (36, -10, 34, 20)):
        ellipse(ctx, cx + dx * s, cy + dy * s, rx * s, ry * s)
        fill_only(ctx, hi, alpha * 0.7)


def _draw_pipe(ctx, cx: float, cy: float, r: float, p: Dict[str, Tuple[float, float, float]], rain: bool):
    """Draw one iconic grey concrete drainage pipe in subtle 3/4 view (barrel receding back-left)."""
    ink = p["ink"]
    dx, dy = -78.0, -30.0
    bx, by = cx + dx, cy + dy

    # cylindrical outer barrel (from front circle back to rear circle)
    ang = math.atan2(dy, dx)
    nx, ny = -math.sin(ang) * r, math.cos(ang) * r
    a0, a1 = math.atan2(ny, nx), math.atan2(-ny, -nx)

    def _barrel_path():
        ctx.move_to(cx + nx, cy + ny)
        ctx.line_to(bx + nx, by + ny)
        # sweep counter-clockwise around the rear (left-back) half of the back cap!
        ctx.arc_negative(bx, by, r, a0, a1)
        ctx.line_to(cx - nx, cy - ny)
        ctx.close_path()

    _barrel_path()
    # curved concrete shading gradient across the barrel
    g = cairo.LinearGradient(cx - 20, cy - r, cx + 20, cy + r)
    g.add_color_stop_rgb(0.0, *p["pipe_hi"])
    g.add_color_stop_rgb(0.45, *p["pipe"])
    g.add_color_stop_rgb(1.0, *p["pipe_d"])
    ctx.set_source(g)
    ctx.fill_preserve()
    stroke(ctx, lw=3.6, col=ink)

    # subtle molded concrete collar band & wet sheen clipped cleanly inside barrel
    ctx.save()
    _barrel_path()
    ctx.clip()
    mx, my = cx + dx * 0.45, cy + dy * 0.45
    ctx.arc_negative(mx, my, r, a0, a1)
    stroke(ctx, lw=2.4, col=ink, alpha=0.32)
    if rain:
        ctx.move_to(cx - 6, cy - r + 16)
        ctx.line_to(bx - 6, by - r + 16)
        stroke(ctx, lw=7.0, col=p["pipe_hi"], alpha=0.55)
    ctx.restore()

    # front circular rim face
    ellipse(ctx, cx, cy, r, r)
    fill_ink(ctx, p["pipe_hi"], lw=3.6, ink=ink)
    # lower rim shade crescent
    ctx.save()
    ellipse(ctx, cx, cy, r - 2, r - 2)
    ctx.clip()
    ellipse(ctx, cx + 10, cy + 16, r, r)
    fill_only(ctx, p["pipe"], 0.65)
    ctx.restore()
    ellipse(ctx, cx, cy, r, r)
    stroke(ctx, lw=3.6, col=ink)

    # inner cylindrical tunnel opening
    ri = r * 0.74
    ellipse(ctx, cx, cy, ri, ri)
    fill_ink(ctx, p["pipe_in"], lw=3.2, ink=ink)
    # depth ring inside tunnel (light bounces near right/bottom lip)
    ctx.save()
    ellipse(ctx, cx, cy, ri - 1.5, ri - 1.5)
    ctx.clip()
    ellipse(ctx, cx - 22, cy - 12, ri * 0.92, ri * 0.92)
    fill_only(ctx, mix(p["pipe_in"], (0, 0, 0), 0.35), 0.85)
    # subtle inner concrete curve highlight on lower-right wall
    ctx.arc(cx, cy, ri - 7, 0.1, 1.35)
    stroke(ctx, lw=5.0, col=p["pipe_d"], alpha=0.5)
    ctx.restore()
    ellipse(ctx, cx, cy, ri, ri)
    stroke(ctx, lw=3.2, col=ink)

    # tiny weathered concrete hairline crack on front rim
    ctx.move_to(cx + r * 0.78, cy - r * 0.35)
    ctx.line_to(cx + r * 0.86, cy - r * 0.28)
    ctx.line_to(cx + r * 0.94, cy - r * 0.32)
    stroke(ctx, lw=1.8, col=ink, alpha=0.45)


def _draw_grass_tuft(ctx, x: float, y: float, s: float, col, hi, ink):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for ang, h, w, c in (
        (-0.48, 36, 9, col), (-0.18, 46, 10, hi), (0.14, 42, 10, col), (0.45, 32, 8, hi)
    ):
        ctx.move_to(-w * 0.5, 0)
        ctx.curve_to(-w * 0.2, -h * 0.5, math.sin(ang) * h * 0.8, -h * 0.8, math.sin(ang) * h, -h)
        ctx.curve_to(math.sin(ang) * h * 0.6 + w * 0.5, -h * 0.55, w * 0.5, -h * 0.2, w * 0.5, 0)
        ctx.close_path()
        fill_ink(ctx, c, lw=2.2, ink=ink)
    ctx.restore()


def draw_dora_park(ctx, tod: str = "day", rain: bool = False):
    """Draw the iconic Doraemon Akichi neighborhood empty lot (1080x1920)."""
    p = _park_palette(tod, rain)
    ink = p["ink"]

    # 1. SKY (y=0..820)
    _vgrad(ctx, 0, 0, W, 860, p["sky0"], p["sky1"])
    if tod == "night" and not rain:
        # crescent/full moon + stars
        mx, my = 815, 220
        g = cairo.RadialGradient(mx, my, 36, mx, my, 180)
        g.add_color_stop_rgba(0, 1.0, 0.96, 0.84, 0.42)
        g.add_color_stop_rgba(1, 1.0, 0.96, 0.84, 0.0)
        ctx.set_source(g)
        ctx.arc(mx, my, 180, 0, 2 * math.pi)
        ctx.fill()
        ellipse(ctx, mx, my, 46, 46)
        fill_only(ctx, hexc("#FFF6D8"))
        rnd = random.Random(21)
        for _ in range(28):
            ellipse(ctx, rnd.uniform(30, W - 30), rnd.uniform(30, 440), rnd.uniform(1.8, 3.0), rnd.uniform(1.8, 3.0))
            fill_only(ctx, (1, 1, 0.92), rnd.uniform(0.55, 0.95))
    elif tod == "sunset" and not rain:
        # warm low golden sun glow behind the neighborhood roofs
        sx, sy = 760, 520
        g = cairo.RadialGradient(sx, sy, 40, sx, sy, 460)
        g.add_color_stop_rgba(0, 1.0, 0.92, 0.64, 0.72)
        g.add_color_stop_rgba(0.45, 1.0, 0.72, 0.42, 0.34)
        g.add_color_stop_rgba(1, 1.0, 0.65, 0.38, 0.0)
        ctx.set_source(g)
        ctx.arc(sx, sy, 460, 0, 2 * math.pi)
        ctx.fill()
        _draw_cloud(ctx, 210, 250, 1.35, p["cloud"], p["cloud_hi"], 0.82)
        _draw_cloud(ctx, 840, 195, 1.15, p["cloud"], p["cloud_hi"], 0.76)
        _draw_cloud(ctx, 560, 350, 0.95, p["cloud"], p["cloud_hi"], 0.62)
    elif rain:
        # heavy layered blue-slate storm clouds
        _draw_cloud(ctx, 180, 175, 1.85, p["cloud"], p["cloud_hi"], 0.94)
        _draw_cloud(ctx, 560, 145, 2.05, p["cloud"], p["cloud_hi"], 0.96)
        _draw_cloud(ctx, 920, 190, 1.75, p["cloud"], p["cloud_hi"], 0.94)
        _draw_cloud(ctx, 360, 305, 1.45, p["cloud"], p["cloud_hi"], 0.72)
        _draw_cloud(ctx, 810, 325, 1.35, p["cloud"], p["cloud_hi"], 0.68)
    else:
        # bright cheerful anime cumulus clouds
        _draw_cloud(ctx, 215, 240, 1.45, p["cloud"], p["cloud_hi"], 0.94)
        _draw_cloud(ctx, 815, 185, 1.28, p["cloud"], p["cloud_hi"], 0.92)
        _draw_cloud(ctx, 550, 355, 0.95, p["cloud"], p["cloud_hi"], 0.86)

    # 2. DISTANT JAPANESE SUBURBAN HOUSES (x=-30..1110, base behind fence around y=820)
    houses = [
        (-24, 245, 255, "roof1", 2),
        (235, 260, 290, "roof2", 2),
        (515, 240, 245, "roof1", 2),
        (780, 310, 305, "roof2", 2),
    ]
    base_y = 835
    for idx, (hx, hw, hh, rkey, floors) in enumerate(houses):
        top_y = base_y - hh
        # house main wall + side shade strip
        ctx.rectangle(hx, top_y, hw, hh + 30)
        fill_ink(ctx, p["house"], lw=3.2, ink=ink)
        ctx.rectangle(hx + hw * 0.74, top_y, hw * 0.26, hh + 30)
        fill_only(ctx, p["house_d"], 0.65)
        ctx.rectangle(hx, top_y, hw, hh + 30)
        stroke(ctx, lw=3.2, col=ink)
        # pitched Japanese gabled tiled roof
        ctx.move_to(hx - 20, top_y + 4)
        ctx.line_to(hx + hw * 0.5, top_y - 86)
        ctx.line_to(hx + hw + 20, top_y + 4)
        ctx.close_path()
        fill_ink(ctx, p[rkey], lw=3.4, ink=ink)
        # subtle roof ridge & tile lines
        line(ctx, hx - 12, top_y - 16, hx + hw + 12, top_y - 16, lw=2.0, col=ink, alpha=0.25)
        line(ctx, hx + hw * 0.2, top_y - 46, hx + hw * 0.8, top_y - 46, lw=2.0, col=ink, alpha=0.25)
        # upstairs windows (cozy warm glow at night/rain!)
        for wi, wx in enumerate((hx + 34, hx + hw - 96)):
            wy = top_y + 38
            ctx.rectangle(wx, wy, 56, 48)
            lit = (tod == "night" or rain) and ((idx + wi) % 2 == 0)
            fill_ink(ctx, p["win_lit"] if lit else p["win_dark"], lw=2.6, ink=ink)
            line(ctx, wx + 28, wy, wx + 28, wy + 48, lw=2.2, col=ink)
            line(ctx, wx, wy + 24, wx + 56, wy + 24, lw=2.0, col=ink)
        # small balcony railing on second house for authentic Tokyo suburbia charm
        if idx == 1:
            ctx.rectangle(hx + 24, top_y + 102, hw - 48, 36)
            fill_ink(ctx, p["house_d"], lw=2.6, ink=ink)
            for rx in range(int(hx + 40), int(hx + hw - 32), 20):
                line(ctx, rx, top_y + 102, rx, top_y + 138, lw=2.0, col=ink)

    # 3. UTILITY POLE & POWER LINES (right side)
    px = 935
    ctx.rectangle(px - 11, 210, 22, 660)
    fill_ink(ctx, p["pole"], lw=3.0, ink=ink)
    # pole transformer canister
    ctx.rectangle(px - 32, 340, 26, 44)
    fill_ink(ctx, mix(p["pole"], (1, 1, 1), 0.12), lw=2.4, ink=ink)
    for yy in (260, 298):
        ctx.rectangle(px - 54, yy, 108, 10)
        fill_ink(ctx, p["pole"], lw=2.4, ink=ink)
        for ix in (-42, -16, 16, 42):
            ellipse(ctx, px + ix, yy - 5, 5, 6)
            fill_ink(ctx, p["house"], lw=1.8, ink=ink)
    for k, dy in enumerate((0, 36)):
        ctx.move_to(-10, 236 + dy)
        ctx.curve_to(290, 330 + dy, 660, 330 + dy, px - 42, 256 + dy)
        stroke(ctx, lw=2.2, col=ink, alpha=0.72)
        ctx.move_to(px + 42, 256 + dy)
        ctx.curve_to(px + 90, 275 + dy, px + 130, 282 + dy, W + 20, 274 + dy)
        stroke(ctx, lw=2.2, col=ink, alpha=0.72)

    # 4. NEIGHBORHOOD TREES & SHRUBS BEHIND FENCE
    tree_clusters = [
        (60, 740, 1.15), (175, 765, 0.95), (495, 760, 1.10),
        (640, 780, 0.90), (855, 755, 1.05), (1030, 745, 1.18),
    ]
    for tx, ty, ts in tree_clusters:
        # trunk peek
        ctx.rectangle(tx - 12 * ts, ty + 20, 24 * ts, 100)
        fill_ink(ctx, p["fence_d"], lw=2.6, ink=ink)
        for dx, dy, r in ((-36, 14, 44), (36, 16, 42), (0, -24, 54), (-16, -2, 46), (20, 4, 44)):
            ellipse(ctx, tx + dx * ts, ty + dy * ts, r * ts, r * 0.88 * ts)
            fill_ink(ctx, p["tree"], lw=2.8, ink=ink)
        for dx, dy, r in ((-14, -30, 28), (18, -16, 24)):
            ellipse(ctx, tx + dx * ts, ty + dy * ts, r * ts, r * 0.78 * ts)
            fill_only(ctx, p["tree_hi"], 0.75)

    # 5. ICONIC AKICHI WOODEN FENCE + LOW CONCRETE RETAINING CURB (y=776..1094)
    fence_top = 776
    curb_top = 1022
    curb_bot = 1094
    # back horizontal support rails
    for ry in (824, 964):
        ctx.rectangle(-10, ry, W + 20, 20)
        fill_ink(ctx, p["fence_d"], lw=2.6, ink=ink)
    # vertical weathered wooden fence planks
    rnd = random.Random(17)
    x = -6
    while x < W + 10:
        pw = rnd.randint(36, 46)
        ph_off = rnd.randint(-6, 5)
        shade = rnd.uniform(-0.08, 0.08)
        col = mix(p["fence"], (1, 1, 1), shade) if shade > 0 else mix(p["fence"], p["fence_d"], -shade * 3.0)
        ctx.rectangle(x, fence_top + ph_off, pw - 2, curb_top - (fence_top + ph_off) + 6)
        fill_ink(ctx, col, lw=2.6, ink=ink)
        # tiny nail dots along rails
        for ny in (834, 974):
            ellipse(ctx, x + pw * 0.5, ny, 2.5, 2.5)
            fill_only(ctx, ink, 0.55)
        x += pw
    # wooden fence posts at intervals
    for post_x in (20, 445, 765, 1040):
        ctx.rectangle(post_x - 14, fence_top - 12, 28, curb_top - fence_top + 18)
        fill_ink(ctx, p["fence_d"], lw=3.0, ink=ink)
    # small classic neighborhood park notice plaque on right fence
    ctx.rectangle(812, 845, 120, 82)
    fill_ink(ctx, mix(p["house"], (1, 1, 1), 0.1), lw=2.8, ink=ink)
    ctx.rectangle(812, 845, 120, 18)
    fill_ink(ctx, mix(hexc("#D8524A"), p["fence"], 0.45 if (rain or tod == "night") else 0.0), lw=2.4, ink=ink)
    for ly in (880, 896, 912):
        line(ctx, 826, ly, 916, ly, lw=3.0, col=ink, alpha=0.45)

    # low concrete cinder-block curb under fence
    ctx.rectangle(-10, curb_top, W + 20, curb_bot - curb_top)
    fill_ink(ctx, p["curb"], lw=3.2, ink=ink)
    ctx.rectangle(-10, curb_top, W + 20, 12)
    fill_only(ctx, mix(p["curb"], (1, 1, 1), 0.28), 0.75)
    for bx in range(40, W, 110):
        line(ctx, bx, curb_top + 12, bx, curb_bot, lw=2.2, col=ink, alpha=0.35)

    # 6. OPEN DIRT & GRASS LOT GROUND (y=1090..1920)
    _vgrad(ctx, 0, 1090, W, H - 1090, p["dirt0"], p["dirt1"])
    line(ctx, 0, 1090, W, 1090, lw=3.2, col=ink)

    # lush green grass border hugging the back fence curb & side edges (leaves center acting area clean!)
    ctx.move_to(-10, 1090)
    ctx.line_to(W + 10, 1090)
    ctx.line_to(W + 10, 1290)
    ctx.curve_to(980, 1260, 920, 1185, 815, 1152)
    ctx.curve_to(685, 1124, 560, 1142, 440, 1155)
    ctx.curve_to(260, 1168, 125, 1205, -10, 1265)
    ctx.close_path()
    fill_ink(ctx, p["grass"], lw=2.8, ink=ink)
    # grass highlight band along curb
    ctx.move_to(-10, 1094)
    ctx.line_to(W + 10, 1094)
    ctx.line_to(W + 10, 1145)
    ctx.curve_to(720, 1112, 340, 1125, -10, 1155)
    ctx.close_path()
    fill_only(ctx, p["grass_hi"], 0.45)

    # subtle organic dirt patches & tiny pebbles across the open lot
    for dx, dy, rx, ry in (
        (610, 1340, 195, 42), (340, 1545, 220, 52), (760, 1685, 210, 48), (470, 1810, 260, 58)
    ):
        ellipse(ctx, dx, dy, rx, ry)
        fill_only(ctx, mix(p["dirt1"], p["dirt0"], 0.35), 0.42)
    rnd_p = random.Random(33)
    for _ in range(22):
        px0 = rnd_p.uniform(40, W - 40)
        py0 = rnd_p.uniform(1210, 1860)
        pr = rnd_p.uniform(4.5, 9.5)
        ellipse(ctx, px0, py0, pr, pr * 0.55)
        fill_ink(ctx, mix(p["dirt1"], ink, 0.25), lw=1.6, ink=ink, alpha=0.55)

    # 7. WET PUDDLES & RIPPLES ON THE DIRT GROUND WHEN RAINING!
    if rain:
        puddles = [
            (685, 1375, 145, 34),
            (255, 1565, 128, 30),
            (745, 1665, 178, 42),
            (415, 1795, 132, 32),
            (925, 1495, 96, 24),
        ]
        for ux, uy, rx, ry in puddles:
            # wet dark mud halo around puddle
            ellipse(ctx, ux, uy + 3, rx * 1.12, ry * 1.16)
            fill_only(ctx, p["puddle_rim"], 0.52)
            # sky-reflective water surface
            ellipse(ctx, ux, uy, rx, ry)
            g = cairo.LinearGradient(ux, uy - ry, ux, uy + ry)
            g.add_color_stop_rgba(0.0, *p["puddle"], 0.85)
            g.add_color_stop_rgba(1.0, *p["sky0"], 0.72)
            ctx.set_source(g)
            ctx.fill_preserve()
            stroke(ctx, lw=2.2, col=p["puddle_rim"], alpha=0.75)
            # glossy reflection streak
            ellipse(ctx, ux - rx * 0.22, uy - ry * 0.25, rx * 0.42, ry * 0.22)
            fill_only(ctx, (0.86, 0.93, 1.0), 0.36)
            # concentric raindrop ripples!
            for r_off, rad in ((-0.18, 0.24), (0.30, 0.16)):
                rcx, rcy = ux + rx * r_off, uy + ry * 0.1
                ellipse(ctx, rcx, rcy, rx * rad, ry * rad * 1.25)
                stroke(ctx, lw=2.0, col=(0.88, 0.95, 1.0), alpha=0.68)
                ellipse(ctx, rcx, rcy, rx * rad * 1.65, ry * rad * 1.9)
                stroke(ctx, lw=1.4, col=(0.88, 0.95, 1.0), alpha=0.40)

    # 8. THE 3 ICONIC STACKED CONCRETE DRAINAGE PIPES ("DOKKAN") — left/midground!
    # Contact shadows grounded on the dirt/grass
    if tod == "sunset" and not rain:
        # warm long afternoon shadow cast to the left-front
        ellipse(ctx, 215, 1168, 235, 36)
        fill_only(ctx, hexc("#5A341C"), 0.32)
    else:
        ellipse(ctx, 228, 1162, 218, 30)
        fill_only(ctx, ink, 0.28)

    # Draw bottom-left, bottom-right, then top-center pipe cleanly stacked!
    r_pipe = 92.0
    _draw_pipe(ctx, 146.0, 1068.0, r_pipe, p, rain)
    _draw_pipe(ctx, 330.0, 1068.0, r_pipe, p, rain)
    # subtle saddle shadow cast by top pipe onto the two lower pipes
    ellipse(ctx, 238.0, 996.0, 86.0, 22.0)
    fill_only(ctx, ink, 0.24)
    _draw_pipe(ctx, 238.0, 908.0, r_pipe, p, rain)

    # cute grass tufts hugging the base of the concrete pipes & fence line
    for gx, gy, gs in (
        (54, 1164, 0.95), (238, 1168, 0.85), (416, 1160, 0.92),
        (560, 1138, 0.82), (835, 1148, 0.90), (988, 1212, 1.05), (48, 1245, 1.0),
    ):
        _draw_grass_tuft(ctx, gx, gy, gs, p["grass"], p["grass_hi"], ink)

    # 9. ATMOSPHERIC LIGHTING PASSES
    if tod == "sunset" and not rain:
        # warm golden afternoon light sweep across park lot
        ctx.move_to(540, 1090)
        ctx.line_to(W + 40, 1090)
        ctx.line_to(W + 40, 1780)
        ctx.line_to(260, 1780)
        ctx.close_path()
        g = cairo.LinearGradient(880, 1090, 320, 1780)
        g.add_color_stop_rgba(0.0, 1.0, 0.85, 0.50, 0.28)
        g.add_color_stop_rgba(1.0, 1.0, 0.80, 0.45, 0.0)
        ctx.set_source(g)
        ctx.fill()
    elif rain:
        # soft misty rain veil + faint background diagonal drizzle streaks
        g = cairo.LinearGradient(0, 0, 0, 1200)
        g.add_color_stop_rgba(0.0, 0.35, 0.45, 0.62, 0.14)
        g.add_color_stop_rgba(1.0, 0.45, 0.56, 0.72, 0.05)
        ctx.rectangle(0, 0, W, 1200)
        ctx.set_source(g)
        ctx.fill()
        rnd_r = random.Random(41)
        for _ in range(52):
            rx0 = rnd_r.uniform(-40, W + 80)
            ry0 = rnd_r.uniform(0, 1750)
            rl = rnd_r.uniform(38, 72)
            line(ctx, rx0, ry0, rx0 - rl * 0.22, ry0 + rl, lw=2.0, col=hexc("#C4DDF6"), alpha=0.34)


# ---------------------------------------------------------------------------
# Matching blurred foreground (wild grass/weed tufts at bottom corners)
# ---------------------------------------------------------------------------
def render_dora_park_fg(tod: str = "day") -> Image.Image:
    night = tod == "night"
    sun = tod == "sunset"
    ink = hexc("#1C1A2C") if night else INK
    leaf = hexc("#2E524A") if night else hexc("#6E8A32") if sun else hexc("#4C9E3A")
    leaf_hi = hexc("#426E62") if night else hexc("#98AE46") if sun else hexc("#74C454")
    stem = hexc("#3A4E48") if night else hexc("#7E8E3E") if sun else hexc("#589642")

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)

    # wild park weed & grass clusters tucked into bottom-left and bottom-right corners
    corners = [
        (30, 1930, 1, 7),
        (1050, 1930, -1, 13),
    ]
    for cx, cy, dx, seed in corners:
        rnd = random.Random(seed)
        # mossy park earth mound at corner base
        ellipse(ctx, cx, cy, 175, 92)
        fill_ink(ctx, mix(leaf, ink, 0.35), lw=4.0, ink=ink)
        # lush fanning grass blades & wild weed leaves
        for i in range(11):
            ang = -math.pi / 2 + dx * rnd.uniform(-0.35, 1.15)
            L = rnd.uniform(155, 275)
            w = rnd.uniform(22, 36)
            col = leaf_hi if i % 2 == 0 else leaf
            ctx.save()
            ctx.translate(cx + dx * rnd.uniform(-35, 75), cy - 30)
            ctx.rotate(ang + math.pi / 2)
            ctx.move_to(-w * 0.5, 0)
            ctx.curve_to(-w * 0.45, -L * 0.55, -w * 0.15, -L * 0.85, 0, -L)
            ctx.curve_to(w * 0.15, -L * 0.85, w * 0.45, -L * 0.55, w * 0.5, 0)
            ctx.close_path()
            fill_ink(ctx, col, lw=4.0, ink=ink)
            ctx.restore()
        # tiny wild clover/dandelion puff peeking out
        fx, fy = cx + dx * 125, cy - 170
        line(ctx, cx + dx * 70, cy - 30, fx, fy, lw=5.0, col=stem)
        ellipse(ctx, fx, fy, 18, 18)
        fill_ink(ctx, hexc("#B8C8DE") if night else hexc("#FFE066"), lw=3.0, ink=ink)

    surf.flush()
    a = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(H, W, 4)
    rgba = np.concatenate([a[:, :, [2, 1, 0]], a[:, :, 3:4]], axis=2).copy()
    al = rgba[:, :, 3:4].astype(np.float32) / 255.0
    rgba[:, :, :3] = np.clip(rgba[:, :, :3].astype(np.float32) / np.maximum(al, 1e-3), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(9))


register_set("dora_park", draw_dora_park, fg_fn=render_dora_park_fg)
