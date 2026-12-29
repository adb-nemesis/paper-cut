#!/usr/bin/env python3
"""
Episode 010 — "Why Pikachu Refused to Go Inside His Pokéball" (v3.1 Clean Snappy 30fps Pipeline).

14 distinct visual action beats across 53.83s (170 words, snappy 190 WPM Aiden VO):
  S01 (b01): Sunny Kanto route hook pull-out -> Ash offers Pokéball -> Pikachu leaps & SLAPS it away!
  S02 (b02-03): Whip to stormy night route -> shivering Pikachu refuses -> fast whip-zoom to fearful teary eyes!
  S03 (b04-05): Iris into warm sunlit hospital -> sick boy patches cracked Pokéball with tape, baby Pikachu hops!
  S04 (b06-07): Rainy night hospital -> "See you tomorrow..." whisper -> happy hop into red beam -> click shut!
  S05 (b08): Weeks in darkness -> silent taped Pokéball rolls across dusty floor under the empty bed!
  S06 (b09): Years later -> Prof. Oak opens ball -> Pikachu pops out eagerly -> pan to EMPTY made bed -> tears!
  S07 (b10): Reframe split -> crying curled Pikachu beside taped ball + glowing "SEE YOU TOMORROW" Polaroid!
  S08 (b11-12): Whip to freezing mud storm -> injured kneeling Ash begs "Get inside!" -> Pikachu stares frozen!
  S09 (b13): Close whip-push -> teary Pikachu steps forward & gently pushes Pokéball shut in Ash's palm!
  S10 (b14): Golden payoff -> Pikachu leaps onto Ash's shoulder blazing gold through the storm, never leaving!
"""
import argparse
import math
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

import toon_cast  # noqa: E402, F401  (must init before cast.* submodule imports)
import sets_pokemon  # noqa: E402, F401  (auto-registers poke_road & poke_hospital)
from cast.pokemon import (Ash, Pikachu, ProfOak, YoungTrainer,  # noqa: E402
                          draw_pokeball, draw_pokeball_glow, draw_pokeball_taped)
from toon_director import Cam, Director, Shot, beat_cams  # noqa: E402
from toon_fx import (K, ambient_dust, callout, light_shafts, look, mini_scene,  # noqa: E402
                     polaroid_card, rain_overlay, reveal_flash, shock_ticks, sparkle,
                     speech_bubble, storm_lightning, warm_sun)
from toon_rig import ActorTrack, cairo, clamp, ease_in_out, ellipse, fill_only, hexc  # noqa: E402

D = Director(
    EP_DIR,
    hook_text="WHY PIKACHU HATED HIS POKEBALL?",
    slug="why_pikachu_hated_his_pokeball",
    look="v3",
    hook_tag="POKEMON HEADCANON",
)
w, we = D.w, D.we
DUR = D.duration

ash = Ash()
pika = Pikachu()
kid = YoungTrainer()
oak = ProfOak()

ASH_ST = dict(s=0.96, sit=0.0, legs_hidden=False, mud=0.0)
PIKA_ST = dict(s=1.06, sit=0.0, legs_hidden=False, curl=0.0, spark_glow=0.0, shadow=True)
OAK_ST = dict(s=0.88, sit=0.0, legs_hidden=False)


# ---------------------------------------------------------------------------
# Episode-specific animated prop helpers (stage space)
# ---------------------------------------------------------------------------
def slapped_pokeball(x0, y0, x1, y1, t0, dur=0.76, t_end=1e9):
    """Pokéball slapped cleanly across the dirt road in a snappy 2-bounce ballistic arc."""
    def fn(ctx, t):
        if t < t0 or t >= t_end:
            return
        u = clamp((t - t0) / dur)
        # horizontal travel eases out as friction slows the ball
        ux = 1.0 - (1.0 - u) ** 1.65
        x = x0 + (x1 - x0) * ux
        # 2 crisp bounces after initial parabolic slap arc
        if u < 0.56:
            v = u / 0.56
            arc = -math.sin(v * math.pi) * 145.0
            y = y0 + (y1 - y0) * (v ** 1.35) + arc
        elif u < 0.82:
            v = (u - 0.56) / 0.26
            y = y1 - math.sin(v * math.pi) * 62.0
        else:
            v = (u - 0.82) / 0.18
            y = y1 - math.sin(v * math.pi) * 20.0
        rot = 480.0 * ux
        lift = max(0.0, y1 - y)
        sk = clamp(1.0 - lift / 360.0, 0.38, 1.0)
        # grounded contact shadow on dirt path
        ctx.save()
        ctx.translate(x, y1 + 30)
        ctx.scale(42 * sk, 10 * sk)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.set_source_rgba(0.16, 0.10, 0.06, 0.28 * sk)
        ctx.fill()
        ctx.restore()
        ctx.save()
        ctx.translate(x, y)
        draw_pokeball(ctx, s=1.35, rot=rot)
        ctx.restore()
    return fn


def rolling_taped_ball(x0, y0, x1, y1, t_roll0, t_roll1, s=1.50):
    """Silent cracked taped Pokéball rolling slowly across the dark floor under the empty bed."""
    def fn(ctx, t):
        u = ease_in_out(clamp((t - t_roll0) / max(1e-3, t_roll1 - t_roll0)))
        x = x0 + (x1 - x0) * u
        y = y0 + (y1 - y0) * u
        rot = u * 430.0  # physical roll rotation
        # soft floor contact shadow
        ctx.save()
        ctx.translate(x, y + 32 * (s / 1.35))
        ctx.scale(48 * (s / 1.35), 11 * (s / 1.35))
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.set_source_rgba(0.05, 0.05, 0.10, 0.42)
        ctx.fill()
        ctx.restore()
        ctx.save()
        ctx.translate(x, y)
        draw_pokeball_taped(ctx, s=s, rot=rot)
        ctx.restore()
    return fn


def floor_taped_ball(x, y, s=1.40, rot=-18.0, btn_red=0.0):
    """Static grounded taped Pokéball resting on the ground."""
    def fn(ctx, t):
        ctx.save()
        ctx.translate(x, y + 30 * (s / 1.35))
        ctx.scale(44 * (s / 1.35), 10 * (s / 1.35))
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.set_source_rgba(0.10, 0.08, 0.12, 0.34)
        ctx.fill()
        ctx.restore()
        ctx.save()
        ctx.translate(x, y)
        draw_pokeball_taped(ctx, s=s, rot=rot, btn_red=btn_red)
        ctx.restore()
    return fn


def button_click_glow(x, y, t0, dur=0.72):
    """Crisp red lock-click glow pulsing on the Pokéball button when it snaps shut."""
    def fn(ctx, t):
        age = t - t0
        if not (0.0 <= age < dur):
            return
        u = age / dur
        a = (1.0 - u) ** 1.3
        r = 16.0 + 46.0 * (1.0 - (1.0 - u) ** 2.2)
        g = cairo.RadialGradient(x, y, 3, x, y, r)
        g.add_color_stop_rgba(0.0, 1.0, 0.88, 0.84, 0.92 * a)
        g.add_color_stop_rgba(0.35, 1.0, 0.24, 0.20, 0.78 * a)
        g.add_color_stop_rgba(1.0, 1.0, 0.20, 0.18, 0.0)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()
    return fn


def creeping_darkness(t0, t1, peak=0.46):
    """Subtle tightening dark vignette around the silent Pokéball as weeks pass in darkness."""
    def fn(ctx, t):
        u = clamp((t - t0) / max(1e-3, t1 - t0))
        a = peak * (0.35 + 0.65 * ease_in_out(u))
        g = cairo.RadialGradient(600, 1110, 160, 600, 1110, 920)
        g.add_color_stop_rgba(0.0, 0.04, 0.05, 0.12, 0.0)
        g.add_color_stop_rgba(1.0, 0.04, 0.05, 0.12, a)
        ctx.save()
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    return fn


def golden_storm_aura(cx, cy, t_start, ramp=0.65, peak=0.46):
    """Warm golden electric light piercing the dark pouring storm around Pikachu & Ash."""
    def fn(ctx, t):
        if t < t_start:
            return
        u = clamp((t - t_start) / max(1e-3, ramp))
        pulse = 0.94 + 0.06 * math.sin((t - t_start) * 11.0)
        a = peak * ease_in_out(u) * pulse
        g = cairo.RadialGradient(cx, cy, 40, cx, cy, 1080)
        g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.56, a)
        g.add_color_stop_rgba(0.42, 1.0, 0.80, 0.28, a * 0.62)
        g.add_color_stop_rgba(1.0, 1.0, 0.72, 0.20, 0.0)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SCREEN)
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    return fn


shots = []

# ===========================================================================
# S01 HOOK (b01, w0-11, 0.00-3.88s): Sunny Kanto route -> Pikachu SLAPS Pokéball away!
# ===========================================================================
t0, t1 = 0.0, w(12, -0.04)
T_SLAP = w(5, 0.0)  # 1.72s ("slapped")
ak = [
    K(0.0, "hold_ball", "happy", x=335, y=1415, **ASH_ST, **look(0.35, 0.75, 0.15)),
    K(w(3), "hold_ball", "smile", dur=0.22, x=350, **look(0.40, 0.80, 0.18)),
    K(T_SLAP, "stand", "surprised", dur=0.12, ease="back", x=330, lean=-6, sweat=0.7,
      prop_r=None, **look(0.42, 0.85, 0.12)),
    K(w(8), "stand", "nervous", dur=0.22, x=330, lean=2, sweat=1.0, **look(0.45, 0.90, 0.35)),
]
pk = [
    K(0.0, "stand", "determined", x=730, y=1405, **PIKA_ST, flip=True, **look(-0.40, -0.80, -0.1)),
    K(w(4), "hop_happy", "feisty", dur=0.26, ease="cubic", x=635, y=1370, ear_droop=0.12,
      **look(-0.45, -0.85, -0.1)),
    K(T_SLAP, "slap_ball", "feisty", dur=0.10, ease="back", x=615, y=1395, **look(-0.42, -0.82, -0.05)),
    K(w(8), "stand", "feisty", dur=0.22, ease="back", x=645, y=1405, head_tilt=-6, **look(-0.40, -0.80, -0.1)),
]
shots.append(Shot(
    "s01_hook", t0, t1, tod="day", set="poke_road",
    cams=[
        Cam(0.0, 1.48, 520, 1105, "linear"),        # fast Naman hook pull-out keeping Ash, ball & Pikachu framed!
        Cam(w(4), 1.02, 540, 1105, "cubic"),        # wide Kanto route reveal right as Pikachu leaps
        Cam(T_SLAP + 0.10, 1.24, 595, 1135, "whip"),  # crisp punch onto the slap!
        Cam(w(8, 0.15), 1.18, 635, 1160, "inout"),  # tracks bouncing Pokéball across dirt road
        Cam(t1, 1.10, 560, 1130, "inout"),
    ],
    actors=[
        ActorTrack(ash, ak, z=2, seed=2),
        ActorTrack(pika, pk, z=3, seed=5),
    ],
    props=[
        (4, slapped_pokeball(500, 1105, 920, 1300, T_SLAP, dur=0.78)),
        (5, sparkle(520, 1105, T_SLAP, size=32, dur=0.45)),
    ],
    overlays=[warm_sun(0.24, center=(540, 420))],
    screen_fx=[callout("SLAP!", 615, 760, T_SLAP, dur=0.78, angle=-8)],
    shakes=[(T_SLAP, 14)],
    trans_in=None,
))
D.sfx += [
    {"time": T_SLAP - 0.04, "type": "whoosh", "gain": 0.65},
    {"time": T_SLAP, "type": "pop", "gain": 0.90},
    {"time": T_SLAP + 0.43, "type": "thump", "gain": 0.55},
    {"time": T_SLAP + 0.64, "type": "thump", "gain": 0.38},
]

# ===========================================================================
# S02 STORM REFUSAL + QUESTION (b02-03, w12-33, 3.88-10.80s): Storm -> refusal -> whip-zoom!
# ===========================================================================
t0, t1 = w(12, -0.04), w(34, -0.04)
ak = [
    K(t0, "hold_ball", "nervous", x=315, y=1415, **ASH_ST, **look(0.42, 0.85, 0.25)),
    K(w(19), "hold_ball", "sad", dur=0.22, x=350, lean=8, **look(0.45, 0.85, 0.28)),
    K(w(24), "hold_ball", "surprised", dur=0.20, x=345, lean=4, **look(0.45, 0.85, 0.25)),
]
pk = [
    K(t0, "cower_rain", "nervous", x=725, y=1405, **PIKA_ST, flip=True, sob=0.45,
      ear_droop=0.88, **look(-0.42, -0.85, 0.1)),
    K(w(19), "stand", "feisty", dur=0.14, ease="back", x=768, lean=-10, ear_droop=0.75,
      mouth="frown", brow=0.82, **look(-0.45, -0.85, 0.0)),
    K(w(24), "cower_rain", "teary", dur=0.24, x=760, ear_droop=1.0, sob=0.55,
      tears=0.55, shine=1.0, **look(-0.42, -0.85, 0.12)),
    K(w(30), "cower_rain", "cry", dur=0.26, x=760, ear_droop=1.0, sob=0.70,
      tears=0.90, shine=1.0, **look(-0.40, -0.80, 0.18)),
]
shots.append(Shot(
    "s02_storm_fear", t0, t1, tod="night", set="poke_road", set_kw=dict(storm=True),
    cams=[
        Cam(t0, 1.06, 535, 1135, "linear"),
        Cam(w(16), 1.24, 585, 1155, "inout"),
        Cam(w(19), 1.38, 620, 1170, "cubic"),               # punch onto flat-out refusal
        Cam(w(24), 1.40, 645, 1175, "inout"),
        Cam(w(25, 0.12), 2.38, 785, 1218, "whip"),          # fast Naman whip-zoom cleanly onto Pikachu's teary eyes!
        Cam(t1, 2.58, 785, 1212, "linear"),
    ],
    actors=[ActorTrack(ash, ak, z=2, seed=2), ActorTrack(pika, pk, z=3, seed=5)],
    bg_layers=[storm_lightning([w(13), w(19), w(24)], dur=0.22, seed=14)],
    overlays=[
        rain_overlay(0.55, count=58, seed=11),
        shock_ticks(760, 1110, w(24, 0.05), dur=0.95, r=86, col="#FFF6D6"),
    ],
    shakes=[(w(14), 12), (w(19), 10), (w(24), 8)],
    trans_in="whip_lr", trans_dur=0.26,
))
D.sfx += [
    {"time": w(13), "type": "thunder", "gain": 0.65},
    {"time": w(19), "type": "thump", "gain": 0.60},
    {"time": w(23), "type": "riser", "gain": 0.50},
    {"time": w(25), "type": "heartbeat", "gain": 0.72},
]

# ===========================================================================
# S03 SUNNY HOSPITAL FLASHBACK (b04-05, w34-58, 10.80-18.14s): Boy + taped ball + baby Pikachu!
# ===========================================================================
t0, t1 = w(34, -0.04), w(59, -0.04)
kk = [
    K(t0, "sit_bed", "sad_smile", x=845, y=1008, s=0.88, flip=True, blush=0.35,
      shadow=False, **look(-0.40, -0.78, 0.25)),
    K(w(49), "hold_taped_ball", "smile", dur=0.22, ease="back", blush=0.40,
      **look(-0.42, -0.82, 0.20)),
    K(w(55), "hold_taped_ball", "joy_closed", dur=0.24, ease="back", blush=0.58,
      head_tilt=4, **look(-0.42, -0.82, 0.20)),
]
pk = [
    K(t0, "stand", "happy", x=415, y=1395, s=0.88, sit=0.0, curl=0.0, spark_glow=0.0,
      **look(0.45, 0.85, -0.35)),
    K(w(37), "hop_happy", "laugh", dur=0.24, ease="back", x=455, **look(0.45, 0.85, -0.35)),
    K(w(42), "stand", "happy", dur=0.22, x=495, **look(0.45, 0.85, -0.35)),
    K(w(52), "hop_happy", "joy_closed", dur=0.22, ease="back", x=518, blush=0.45, **look(0.45, 0.85, -0.35)),
    K(w(56), "sit", "happy", dur=0.22, x=520, blush=0.40, **look(0.45, 0.85, -0.35)),
]
shots.append(Shot(
    "s03_hospital_day", t0, t1, tod="day", set="poke_hospital", flashback=0.32,
    cams=[
        Cam(t0, 1.04, 540, 1085, "linear"),                 # warm wide sunlit hospital room!
        Cam(w(41), 1.40, 745, 915, "inout"),                # gentle push toward sick boy on bed
        Cam(w(47), 1.54, 755, 865, "inout"),
        Cam(w(52, 0.12), 1.72, 770, 845, "cubic"),          # clean close-up on patched taped Pokéball + smile!
        Cam(t1, 1.22, 650, 1020, "inout"),                  # warm pull-out uniting boy & baby Pikachu
    ],
    actors=[ActorTrack(kid, kk, z=2, seed=4), ActorTrack(pika, pk, z=3, seed=5)],
    props=[
        (5, sparkle(698, 882, w(52), size=34, dur=0.65)),
        (5, sparkle(698, 882, w(55), size=30, dur=0.65)),
    ],
    overlays=[
        warm_sun(0.28, center=(310, 480)),
        light_shafts(110, 520, 235, 1450, 320, 0.16, 4),
        ambient_dust(14, seed=7, strength=0.42),
    ],
    trans_in="iris_portal", trans_dur=0.38,
))
D.sfx += [
    {"time": w(36), "type": "sparkle", "gain": 0.45},
    {"time": w(37), "type": "pop", "gain": 0.45},
    {"time": w(52), "type": "sparkle", "gain": 0.52},
    {"time": w(55), "type": "chime", "gain": 0.40},
]

# ===========================================================================
# S04 RAINY NIGHT PROMISE & CLICK SHUT (b06-07, w59-81, 18.14-24.92s)
# ===========================================================================
t0, t1 = w(59, -0.04), w(82, -0.04)
T_OPEN = w(71, 0.05)    # 21.69s ("Pikachu hopped inside")
T_VANISH = w(73, 0.25)  # 22.67s (flashes into red capture energy!)
T_CLICK = w(80, 0.0)    # 24.22s ("clicked shut")

kk = [
    K(t0, "whisper_soft", "sad_smile", x=845, y=1008, s=0.88, flip=True, shadow=False,
      shine=0.55, **look(-0.40, -0.78, 0.25)),
    K(w(65), "whisper_soft", "talk_soft", dur=0.22, blush=0.40, shine=0.75,
      **look(-0.42, -0.82, 0.22)),
    K(T_OPEN, "hold_taped_ball", "sad_smile", dur=0.16, prop_r="pokeball_glow",
      **look(-0.42, -0.82, 0.15)),
    K(T_VANISH, "hold_taped_ball", "teary", dur=0.14, prop_r="pokeball_taped",
      shine=1.0, can_blink=False, **look(-0.40, -0.78, 0.20)),
    K(T_CLICK, "whisper_soft", "sad_smile", dur=0.18, prop_r="pokeball_taped",
      eyes="sad_closed", tears=0.45, head_tilt=10, can_blink=False),
]
pk = [
    K(t0, "sit", "happy", x=495, y=1325, s=0.88, sit=1.0, curl=0.0, spark_glow=0.0,
      **look(0.45, 0.85, -0.35)),
    K(w(67), "stand", "happy", dur=0.22, x=535, y=1325, **look(0.45, 0.85, -0.35)),
    K(w(71), "hop_happy", "laugh", dur=0.42, ease="cubic", x=622, y=1115, shadow=False,
      **look(0.42, 0.80, -0.35)),
    K(w(73), "hop_happy", "joy_closed", dur=0.24, ease="cubic", x=682, y=940, s=0.42,
      alpha=0.85, shadow=False),
    K(T_VANISH, "hop_happy", "joy_closed", dur=0.04, x=695, y=882, s=0.18, alpha=0.0, shadow=False),
]
shots.append(Shot(
    "s04_promise_click", t0, t1, tod="night", set="poke_hospital", flashback=0.18,
    cams=[
        Cam(t0, 1.10, 565, 960, "linear"),                  # shows rainy window + warm bedside lamp!
        Cam(w(64), 1.28, 675, 945, "inout"),                # clean two-shot for speech bubble!
        Cam(w(71), 1.28, 650, 955, "inout"),                # frames joyful hop clearly ABOVE caption!
        Cam(w(76), 2.24, 718, 868, "whip"),                 # crisp zoom onto red button clicking shut!
        Cam(t1, 2.38, 718, 868, "linear"),
    ],
    actors=[
        ActorTrack(kid, kk, z=2, seed=4, talk=[(w(65), we(70))]),
        ActorTrack(pika, pk, z=3, seed=5),
    ],
    overlays=[
        reveal_flash(T_VANISH - 0.04, dur=0.34, col=(1.0, 0.34, 0.30), peak=0.85),
        button_click_glow(698, 882, T_CLICK, dur=0.68),
        sparkle(698, 882, T_CLICK, size=28, dur=0.50, col=(1.0, 0.50, 0.45)),
    ],
    # Speech bubble cleanly left of boy's head, clears at 22.15s BEFORE the 23.46s zoom!
    screen_fx=[speech_bubble("See you tomorrow...", 345, 455, w(65, 0.05), dur=2.15, tail=(185, 118))],
    shakes=[(T_CLICK, 7)],
    trans_in="dissolve", trans_dur=0.30,
))
D.sfx += [
    {"time": w(60), "type": "thunder", "gain": 0.38},
    {"time": w(72), "type": "pop", "gain": 0.55},
    {"time": T_VANISH, "type": "sparkle", "gain": 0.65},
    {"time": T_CLICK, "type": "thump", "gain": 0.72},
    {"time": T_CLICK + 0.02, "type": "pop", "gain": 0.55},
]

# ===========================================================================
# S05 WEEKS IN DARKNESS / ROLLED UNDER BED (b08, w82-94, 24.92-28.88s)
# ===========================================================================
t0, t1 = w(82, -0.04), w(95, -0.04)
shots.append(Shot(
    "s05_under_bed", t0, t1, tod="night", set="poke_hospital", set_kw=dict(empty=True), fg=False,
    cams=[
        Cam(t0, 1.88, 465, 1110, "linear"),                 # tight on lone taped Pokéball in dark dust
        Cam(w(87), 2.12, 485, 1115, "inout"),               # weeks pass...
        Cam(w(91), 1.86, 685, 1105, "cubic"),               # smooth tracking pan right under empty bed!
        Cam(t1, 1.98, 755, 1085, "inout"),
    ],
    props=[(3, rolling_taped_ball(430, 1138, 775, 1114, w(88), w(94, 0.15), s=1.48))],
    overlays=[
        creeping_darkness(t0, t1, peak=0.46),
        ambient_dust(18, seed=23, strength=0.42),
    ],
    trans_in="dissolve", trans_dur=0.28,
))
D.sfx += [
    {"time": w(84), "type": "heartbeat", "gain": 0.62},
    {"time": w(87), "type": "heartbeat", "gain": 0.58},
    {"time": w(91), "type": "paper_rustle", "gain": 0.35},
    {"time": w(94), "type": "thump", "gain": 0.38},
]

# ===========================================================================
# S06 PROF OAK OPENS IT -> EMPTY HOSPITAL ROOM (b09, w95-106, 28.88-32.62s)
# ===========================================================================
t0, t1 = w(95, -0.04), w(107, -0.04)
T_REL = w(98, 0.10)  # 30.02s ("opened it")
ok = [
    K(t0, "stand", "sad_smile", x=125, y=1365, **OAK_ST, **look(0.40, 0.80, 0.10)),
    K(w(95, 0.08), "stand", "sad_smile", dur=0.68, gait="walk", ease="linear", x=245, walk_steps=2,
      **look(0.40, 0.80, 0.10)),
    K(T_REL, "surprised_look", "surprised", dur=0.14, ease="back", x=245, prop_r="pokeball_glow",
      **look(0.42, 0.85, 0.05)),
    K(w(103), "hold_ball", "sad", dur=0.24, x=245, prop_r="pokeball_taped",
      **look(0.45, 0.85, 0.15)),
]
pk = [
    K(t0, "hop_happy", "happy", x=520, y=1345, s=0.96, alpha=0.0, shadow=False, **look(0.45, 0.85, -0.25)),
    K(T_REL, "hop_happy", "happy", dur=0.18, ease="back", x=535, y=1345, s=0.96, alpha=1.0, shadow=True,
      **look(0.45, 0.85, -0.25)),
    K(w(102), "stand", "shock", dur=0.14, ease="back", x=540, ear_droop=0.65, **look(0.45, 0.85, -0.20)),
    K(w(105), "cower_rain", "cry", dur=0.22, x=540, ear_droop=1.0, tears=1.0, sob=0.72,
      **look(0.42, 0.80, -0.15)),
]
shots.append(Shot(
    "s06_oak_empty", t0, t1, tod="day", set="poke_hospital", set_kw=dict(empty=True),
    cams=[
        Cam(t0, 1.24, 345, 1080, "linear"),                 # tracks Oak walking into dusty room
        Cam(T_REL, 1.18, 475, 1095, "cubic"),               # Oak opens ball -> Pikachu pops out cleanly!
        Cam(w(102, 0.15), 1.34, 735, 1020, "cubic"),        # smooth pan right onto EMPTY made bed (Pikachu clear of caption!)
        Cam(w(105), 1.10, 625, 1095, "inout"),              # pulls back to crying Pikachu + empty bed
        Cam(t1, 1.14, 620, 1100, "linear"),
    ],
    actors=[ActorTrack(oak, ok, z=2, seed=6), ActorTrack(pika, pk, z=3, seed=5)],
    overlays=[
        reveal_flash(T_REL - 0.04, dur=0.28, col=(1.0, 0.92, 0.90), peak=0.88),
        shock_ticks(540, 1075, w(102, 0.05), dur=0.68, r=82, col="#2A1E18"),
        ambient_dust(20, seed=19, strength=0.45),
    ],
    trans_in="tear_slide_lr", trans_dur=0.28,
))
D.sfx += [
    {"time": w(95, 0.12), "type": "step", "gain": 0.35},
    {"time": w(96, 0.08), "type": "step", "gain": 0.35},
    {"time": T_REL, "type": "pop", "gain": 0.65},
    {"time": T_REL + 0.03, "type": "sparkle", "gain": 0.60},
    {"time": w(105), "type": "heartbeat", "gain": 0.72},
]

# ===========================================================================
# S07 THE REFRAME + POLAROID MEMORY (b10, w107-118, 32.62-36.92s)
# ===========================================================================
t0, t1 = w(107, -0.04), w(119, -0.04)
pk = [
    K(t0, "curl_sleep", "cry", x=445, y=1325, s=1.08, eyes="sad_closed", mouth="wavy",
      tears=0.90, sob=0.42, ear_droop=1.0, **look(0.25, 0.45, 0.15)),
    K(w(114), "curl_sleep", "cry", dur=0.28, x=445, y=1325, eyes="sad_closed", mouth="wavy",
      tears=1.0, sob=0.60, ear_droop=1.0),
]


def boy_and_pika_memory(ctx, x, y, ww, hh, t):
    mini_scene(kid, "hold_taped_ball", "happy", bg=("#FDE8BE", "#F0BE7C"), scale=0.42,
               dx=92, flip=True, blush=0.45)(ctx, x, y, ww, hh, t)
    mini_scene(pika, "hop_happy", "laugh", bg=None, scale=0.50, dx=-96, blush=0.40)(ctx, x, y, ww, hh, t)


shots.append(Shot(
    "s07_reframe", t0, t1, tod="night", set="poke_road", set_kw=dict(storm=False),
    cams=[
        Cam(t0, 1.56, 530, 1205, "linear"),                 # tight on curled crying Pikachu + taped ball
        Cam(w(112), 1.68, 535, 1195, "inout"),
        Cam(w(114, 0.10), 1.04, 540, 1015, "cubic"),        # smooth pull-out revealing memory Polaroid!
        Cam(t1, 1.08, 540, 1000, "linear"),
    ],
    actors=[ActorTrack(pika, pk, z=2, seed=5)],
    props=[(3, floor_taped_ball(645, 1292, s=1.45, rot=-16.0))],
    overlays=[
        polaroid_card(boy_and_pika_memory, 540, 560, w(113, 0.12), t1 + 0.2,
                      w=470, h=355, tilt=-5.0, caption="SEE YOU TOMORROW"),
    ],
    trans_in="split", trans_dur=0.38,
))
D.sfx += [
    {"time": w(112), "type": "boom", "gain": 0.48},
    {"time": w(113, 0.12), "type": "paper_rustle", "gain": 0.58},
    {"time": w(113, 0.14), "type": "sparkle", "gain": 0.42},
]

# ===========================================================================
# S08 STORM CLIMAX — ASH BEGS IN THE MUD (b11-12, w119-142, 36.92-45.50s)
# ===========================================================================
t0, t1 = w(119, -0.04), w(143, -0.04)
ak = [
    K(t0, "kneel_storm", "cry", x=345, y=1425, s=1.00, mud=1.0, prop_r=None,
      sob=0.72, tears=0.75, **look(0.35, 0.72, 0.25)),
    K(w(133), "kneel_storm", "cry", dur=0.18, ease="back", x=350, mud=1.0,
      prop_r="pokeball_taped", sob=0.82, tears=1.0, **look(0.42, 0.85, 0.10)),
    K(w(138), "kneel_storm", "wail", dur=0.20, x=350, mud=1.0,
      prop_r="pokeball_taped", sob=0.95, tears=1.0, head_tilt=4, **look(0.42, 0.85, 0.10)),
]
pk = [
    K(t0, "stand", "nervous", x=765, y=1415, **PIKA_ST, flip=True, ear_droop=0.68,
      **look(-0.45, -0.85, 0.0)),
    K(w(134), "stand", "shock", dur=0.14, ease="back", x=765, ear_droop=0.85, shine=1.0,
      **look(-0.45, -0.85, 0.05)),
    K(w(140), "cower_rain", "teary", dur=0.22, x=760, ear_droop=0.95, tears=0.65, sob=0.52,
      shine=1.0, **look(-0.45, -0.85, 0.05)),
]
shots.append(Shot(
    "s08_storm_beg", t0, t1, tod="night", set="poke_road", set_kw=dict(storm=True),
    cams=[
        Cam(t0, 1.04, 540, 1140, "linear"),
        Cam(w(125), 1.56, 375, 1150, "cubic"),              # dramatic push onto muddy kneeling Ash!
        Cam(w(133), 1.12, 550, 1165, "cubic"),              # pulls out to two-shot: Ash begs -> Pikachu frozen!
        Cam(w(140), 1.18, 560, 1170, "inout"),
        Cam(t1, 1.24, 570, 1170, "linear"),
    ],
    actors=[
        ActorTrack(ash, ak, z=2, seed=2, talk=[(w(138), we(142))]),
        ActorTrack(pika, pk, z=3, seed=5),
    ],
    bg_layers=[storm_lightning([w(121), w(132), w(139)], dur=0.22, seed=29)],
    overlays=[
        rain_overlay(0.58, count=64, seed=17),
        shock_ticks(765, 1115, w(135, 0.08), dur=0.85, r=88, col="#FFF6D6"),
    ],
    # Speech bubble well above Ash's cap, clears cleanly at 44.81s before next shot!
    screen_fx=[speech_bubble("Get inside!", 340, 610, w(138), dur=1.45, tail=(20, 115))],
    shakes=[(w(122), 14), (w(132), 10), (w(139), 12)],
    trans_in="whip_lr", trans_dur=0.26,
))
D.sfx += [
    {"time": w(121), "type": "thunder", "gain": 0.72},
    {"time": w(135), "type": "heartbeat", "gain": 0.75},
    {"time": w(139), "type": "thunder", "gain": 0.55},
]

# ===========================================================================
# S09 THE PUSH — PIKACHU SHUTS THE BALL IN ASH'S PALM (b13, w143-156, 45.50-49.64s)
# ===========================================================================
t0, t1 = w(143, -0.04), w(157, -0.04)
ak = [
    K(t0, "kneel_storm", "cry", x=350, y=1425, s=1.00, mud=1.0, prop_r="pokeball_taped",
      sob=0.52, tears=0.90, **look(0.42, 0.85, 0.10)),
    K(w(151), "kneel_storm", "surprised", dur=0.20, x=350, mud=1.0, prop_r="pokeball_taped",
      sob=0.0, tears=0.65, shine=1.0, **look(0.42, 0.85, 0.05)),
    K(w(154), "hug_pika", "sad_smile", dur=0.28, x=360, sit=1.0, mud=1.0, prop_r=None,
      tears=0.65, shine=1.0, head_tilt=4, **look(0.42, 0.85, 0.05)),
]
pk = [
    K(t0, "stand", "teary", x=745, y=1415, **PIKA_ST, flip=True, ear_droop=0.62, shine=1.0,
      **look(-0.45, -0.85, 0.0)),
    K(w(148), "stand", "teary", dur=0.78, gait="walk", ease="linear", x=612, walk_steps=3,
      ear_droop=0.25, shine=1.0, **look(-0.45, -0.85, 0.0)),
    K(w(150, 0.30), "push_ball", "teary", dur=0.18, ease="cubic", x=598, ear_droop=0.14,
      shine=1.0, **look(-0.45, -0.85, 0.05)),
    K(w(154), "stand", "sad_smile", dur=0.24, x=590, ear_droop=0.0, spark_glow=0.26,
      shine=0.9, **look(-0.42, -0.82, -0.15)),
]
shots.append(Shot(
    "s09_push_shut", t0, t1, tod="night", set="poke_road", set_kw=dict(storm=True),
    cams=[
        Cam(t0, 1.32, 570, 1170, "linear"),
        Cam(w(146), 1.58, 565, 1185, "whip"),               # whip push keeping BOTH Ash's face & Pikachu framed!
        Cam(w(149), 1.72, 525, 1190, "cubic"),              # tracks Pikachu walking forward to Ash's palm
        Cam(w(151), 1.88, 505, 1195, "cubic"),              # intimate close-up on the gentle push!
        Cam(t1, 1.48, 495, 1165, "inout"),
    ],
    actors=[ActorTrack(ash, ak, z=2, seed=2), ActorTrack(pika, pk, z=3, seed=5)],
    overlays=[
        rain_overlay(0.46, count=50, seed=23),
        sparkle(515, 1210, w(151), size=34, dur=0.78),
    ],
    trans_in=None,
))
D.sfx += [
    {"time": w(146), "type": "heartbeat", "gain": 0.78},
    {"time": w(148), "type": "step", "gain": 0.32},
    {"time": w(149), "type": "step", "gain": 0.32},
    {"time": w(151), "type": "pop", "gain": 0.58},
    {"time": w(151, 0.02), "type": "sparkle", "gain": 0.62},
    {"time": w(151, 0.05), "type": "heartbeat", "gain": 0.65},
]

# ===========================================================================
# S10 GOLDEN PAYOFF — SHOULDER GLOW THROUGH THE STORM (b14, w157-end, 49.64-53.91s)
# ===========================================================================
t0, t1 = w(157, -0.04), DUR + 0.08
ak = [
    # Continuous from S09 (x=360 -> stands proudly to x=455 while Pikachu stays right!)
    K(t0, "hug_pika", "sad_smile", x=380, y=1425, s=1.00, sit=1.0, mud=0.8, prop_r=None,
      tears=0.55, shine=0.9, **look(0.35, 0.65, 0.05)),
    K(w(158, 0.10), "stand", "smile", dur=0.45, ease="cubic", x=455, y=1430, s=1.02, sit=0.0, mud=0.6,
      tears=0.40, shine=0.8, **look(0.28, 0.55, -0.10)),
    # Proud heroic stance: screen-LEFT fist raised, screen-RIGHT shoulder flat & open for Pikachu!
    K(w(161), "stand", "joy_closed", dur=0.24, ease="back", x=455, y=1430, s=1.02, mud=0.5,
      arm_l_sh=118, arm_l_el=24, hand_l="fist", arm_r_sh=26, arm_r_el=-58, hand_r="fist",
      blush=0.45, tears=0.25, **look(0.22, 0.45, -0.10)),
    K(w(165), "stand", "laugh", dur=0.28, x=455, y=1430, s=1.02, mud=0.45,
      arm_l_sh=124, arm_l_el=20, hand_l="fist", arm_r_sh=26, arm_r_el=-58, hand_r="fist",
      blush=0.52, tears=0.15, head_tilt=-3, **look(0.0, 0.0, 0.0)),
]
pk = [
    # Continuous from S09 (x=590 on Ash's right -> hops straight up onto Ash's RIGHT shoulder!)
    K(t0, "stand", "sad_smile", x=595, y=1415, s=0.96, flip=True, spark_glow=0.32, shadow=True,
      **look(-0.35, -0.65, -0.20)),
    K(w(158, 0.14), "hop_happy", "laugh", dur=0.34, ease="cubic", x=615, y=1165, s=0.82, flip=True,
      spark_glow=0.62, shadow=False, **look(-0.25, -0.45, -0.10)),
    # Perches cleanly ON Ash's outer screen-right shoulder (x=572 -> ZERO overlap on Ash's face!)
    K(w(160, 0.14), "perch_glow", "glow_proud", dur=0.28, ease="back", x=574, y=1042, s=0.70, flip=True,
      spark_glow=0.88, shadow=False, **look(-0.15, -0.25, 0.0)),
    K(w(164), "perch_glow", "glow_proud", dur=0.26, x=574, y=1042, s=0.70, flip=True,
      spark_glow=0.96, eyes="happy", mouth="grin", blush=0.52, shadow=False, **look(0.0, 0.0, 0.0)),
]
shots.append(Shot(
    "s10_golden_payoff", t0, t1, tod="night", set="poke_road", set_kw=dict(storm=True),
    cams=[
        Cam(t0, 1.44, 495, 1155, "linear"),
        Cam(w(160, 0.10), 1.24, 515, 1020, "cubic"),        # tracks Pikachu leaping onto Ash's shoulder!
        Cam(w(164), 1.04, 520, 1045, "inout"),              # heroic pull-out showing blazing gold in storm!
        Cam(t1, 1.26, 510, 965, "inout"),                   # warm emotional push-in finish!
    ],
    actors=[ActorTrack(ash, ak, z=2, seed=2), ActorTrack(pika, pk, z=3, seed=5)],
    props=[
        (5, sparkle(655, 895, w(162), size=34, dur=0.85)),
        (5, sparkle(525, 815, w(163), size=30, dur=0.85)),
        (5, sparkle(645, 985, w(165), size=32, dur=0.85)),
    ],
    overlays=[
        rain_overlay(0.38, count=46, seed=31),
        golden_storm_aura(545, 955, w(161, 0.15), ramp=0.65, peak=0.30),
        reveal_flash(w(162), dur=0.30, col=(1.0, 0.94, 0.56), peak=0.28),
    ],
    trans_in=None,
))
D.sfx += [
    {"time": w(158), "type": "whoosh", "gain": 0.55},
    {"time": w(160, 0.14), "type": "pop", "gain": 0.65},
    {"time": w(162), "type": "sparkle", "gain": 0.78},
    {"time": w(164), "type": "chime", "gain": 0.62},
    {"time": w(166), "type": "thunder", "gain": 0.35},
]

D.shots = shots

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip", nargs=2, type=float, default=None)
    ap.add_argument("--out", default=os.path.join(EP_DIR, "out"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.check:
        n = 30
        times = [min(DUR - 0.15, 0.20 + i * (DUR - 0.40) / (n - 1)) for i in range(n)]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=260))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, workers=a.workers, cover_t=w(5, 0.22), script_path=os.path.abspath(__file__))
