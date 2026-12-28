#!/usr/bin/env python3
"""
Episode 006 — "Why Nobita Always Lost" (benchmark episode for the new toon_rig engine).

Every narration line is ACTED: keys are anchored to word indices (see audio/voice_timing.json).
    w(i)  -> start time of word i,  we(i) -> end time of word i

Run:
    .venv/bin/python3 episodes/006-why-nobita-always-lost/render_episode.py --check     # proof sheet + motion strips
    .venv/bin/python3 episodes/006-why-nobita-always-lost/render_episode.py             # full render
"""
import argparse
import os
import sys

EP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(EP_DIR))
sys.path.insert(0, os.path.join(ROOT, "engine"))

from toon_cast import PROPS, Doraemon, Nobita  # noqa: E402
from toon_director import Cam, Director, Shot  # noqa: E402
from toon_fx import (K, MemoryTV, callout, crumbs, exclaim, rps_pumps, sparkle, table_prop,  # noqa: E402
                     tv_glow, warm_sun)
from toon_rig import ActorTrack  # noqa: E402

D = Director(EP_DIR, hook_text="WHY NOBITA ALWAYS LOST?", slug="why_nobita_always_lost")
w, we = D.w, D.we
DUR = D.duration
dora, nobi = Doraemon(), Nobita()

# Time TV whose screen shows a tiny crying Doraemon (memory) once switched on
tv = MemoryTV(PROPS, Doraemon(), pose="sit", expr="wail")
set_tv_time = tv.clock

NOBI_SEAT = dict(x=318, y=1502, s=0.98, sit=1.0, legs_hidden=True)
DORA_SEAT = dict(x=772, y=1500, s=1.0, sit=1.0, legs_hidden=True)
LOOK_D = dict(head_turn=0.38, pupil_x=0.75, pupil_y=0.0)     # Nobita looks at Doraemon
LOOK_N = dict(head_turn=-0.35, pupil_x=-0.75, pupil_y=0.0)   # Doraemon looks at Nobita
LOOK_PLATE_N = dict(head_turn=0.25, pupil_x=0.55, pupil_y=0.65)
LOOK_PLATE_D = dict(head_turn=-0.25, pupil_x=-0.55, pupil_y=0.6)

shots = []

# ---------------------------------------------------------------------------
# S1 HOOK (w0-12): evening game for the last dorayaki
# ---------------------------------------------------------------------------
t0, t1 = 0.0, w(13, -0.05)
nk = [K(0, "sit_table", "happy", **NOBI_SEAT, **LOOK_PLATE_N),
      K(w(2), None, "happy", **LOOK_D),
      K(w(5), "rps_ready", "determined", dur=0.16, ease="back", **LOOK_D)]
nk += rps_pumps([w(6), w(7), w(8)])
nk += [K(w(11), None, "happy", **LOOK_PLATE_N)]
dk = [K(0, "sit_table", "happy", **DORA_SEAT, **LOOK_PLATE_D),
      K(w(4), None, "smile", **LOOK_N),
      K(w(5), "rps_ready", "determined", dur=0.16, ease="back", **LOOK_N)]
dk += rps_pumps([w(6), w(7), w(8)])
dk += [K(w(11), None, "happy", shine=1.0, **LOOK_PLATE_D)]
shots.append(Shot("s01_hook", t0, t1, tod="sunset",
                  cams=[Cam(0, 1.34, 540, 1210), Cam(1.7, 1.0, 540, 1150), Cam(t1, 1.04, 540, 1160)],
                  actors=[ActorTrack(nobi, nk, z=1, seed=3), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(5, table_prop()), (9, sparkle(560, 1330, w(11), 30))],
                  overlays=[warm_sun(0.28)], trans_in=None))
D.sfx += [{"time": w(t), "type": "pop", "gain": 0.45} for t in (6, 7, 8)]

# ---------------------------------------------------------------------------
# S2 ROUND HANDS (w13-27): close on Doraemon studying his round hand -> ROCK!
# ---------------------------------------------------------------------------
t0, t1 = w(13, -0.05), w(28, -0.05)
dk = [K(t0, "sit_table", "neutral", **DORA_SEAT, **LOOK_N),
      K(w(13), "look_hand", "surprised", dur=0.2, head_turn=0.15, pupil_x=0.65, pupil_y=-0.1),
      K(w(16), None, None, dur=0.1, arm_r_tgt=(92, -318)),
      K(w(16, 0.18), None, None, dur=0.1, arm_r_tgt=(66, -300)),
      K(w(16, 0.36), None, None, dur=0.1, arm_r_tgt=(92, -318)),
      K(w(17), None, "nervous", head_tilt=-7, pupil_x=0.7, pupil_y=0.1),
      K(w(22), None, "lost", head_tilt=-9),
      K(w(23), "rps_ready", "determined", dur=0.16, ease="back", head_tilt=0, head_turn=-0.2, pupil_x=-0.6),
      K(w(26), "rps_throw", "laugh", dur=0.08, ease="cubic")]
nk = [K(t0, "sit_table", "smile", **NOBI_SEAT, **LOOK_D)]
shots.append(Shot("s02_round_hands", t0, t1, tod="sunset",
                  cams=[Cam(t0, 1.62, 742, 1120), Cam(w(23), 1.72, 742, 1110), Cam(w(26), 1.5, 700, 1150, "cubic")],
                  actors=[ActorTrack(nobi, nk, z=1, seed=3), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(5, table_prop())], overlays=[warm_sun(0.26)],
                  screen_fx=[callout("ROCK!", 360, 700, w(26, 0.05), 1.2, -7)],
                  shakes=[(w(26, 0.04), 14)], trans_in="tear_slide_lr"))
D.sfx += [{"time": w(16), "type": "pop", "gain": 0.35}, {"time": w(26, 0.04), "type": "thump", "gain": 0.8}]

# ---------------------------------------------------------------------------
# S3 GAME + GOBBLE + SCRATCH (w28-46)
# ---------------------------------------------------------------------------
t0, t1 = w(28, -0.05), w(47, -0.12)
T_TAKE = w(36, 0.12)
nk = [K(t0, "rps_ready", "determined", **NOBI_SEAT, **LOOK_D)]
nk += rps_pumps([w(29), w(30)])
nk += [K(w(32), "rps_scissors", "smile", dur=0.08, ease="cubic", **LOOK_D),
       K(w(34), None, "surprised", pupil_x=0.6, pupil_y=0.3),
       K(w(35), "slump", "lost", dur=0.22, head_turn=0.1, pupil_y=0.4),
       K(w(40), "sit_table", "smile", **LOOK_D),
       K(w(42), "scratch_head", "shy", dur=0.2),
       K(w(42, 0.2), None, None, dur=0.1, arm_r_tgt=(74, -652)),
       K(w(42, 0.4), None, None, dur=0.1, arm_r_tgt=(54, -636)),
       K(w(42, 0.6), None, None, dur=0.1, arm_r_tgt=(74, -652)),
       K(w(42, 0.8), None, None, dur=0.1, arm_r_tgt=(54, -636)),
       K(w(45, 0.05), "sit_table", "sad_smile", dur=0.4, head_turn=0.2, pupil_x=0.45, pupil_y=0.7)]
dk = [K(t0, "rps_ready", "determined", **DORA_SEAT, **LOOK_N)]
dk += rps_pumps([w(29), w(30)])
dk += [K(w(32), "rps_throw", "determined", dur=0.08, ease="cubic", **LOOK_N),
       K(w(34), None, "surprised", pupil_x=-0.6, pupil_y=0.3),
       K(w(35), "cheer", "laugh", dur=0.14, ease="back"),
       K(w(36), "hold_dora_r", "happy", dur=0.2, **LOOK_PLATE_D),
       K(w(37), "eat", "eat", dur=0.14),
       K(w(37, 0.22), None, "laugh", dur=0.06),
       K(w(37, 0.42), None, "eat", dur=0.06),
       K(w(39), "hands_chest", "joy_closed", dur=0.2, prop_r=None),
       K(w(41), None, "happy", **LOOK_N)]
shots.append(Shot("s03_game", t0, t1, tod="sunset",
                  cams=[Cam(t0, 1.06, 540, 1150), Cam(w(32, -0.01), 1.06, 540, 1150, "linear"),
                        Cam(w(32), 1.42, 545, 1070, "linear"), Cam(w(35, -0.01), 1.42, 545, 1070, "linear"),
                        Cam(w(35), 1.0, 540, 1150, "linear"), Cam(w(40), 1.04, 520, 1150),
                        Cam(w(46, 0.3), 1.55, 340, 1090)],
                  actors=[ActorTrack(nobi, nk, z=1, seed=3), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(5, table_prop(item_until=T_TAKE))], overlays=[warm_sun(0.26)],
                  shakes=[(w(32, 0.02), 9)], trans_in="tear_slide_rl"))
D.sfx += [{"time": w(t), "type": "pop", "gain": 0.4} for t in (29, 30)]
D.sfx += [{"time": w(32, 0.02), "type": "thump", "gain": 0.7}, {"time": w(35), "type": "pop", "gain": 0.6},
          {"time": w(37), "type": "pop", "gain": 0.4}, {"time": w(37, 0.42), "type": "pop", "gain": 0.4}]

# ---------------------------------------------------------------------------
# S4 NIGHT + TIME TV (w47-64)
# ---------------------------------------------------------------------------
t0, t1 = w(47, -0.12), w(65, -0.1)
DN = dict(x=830, y=1500, s=0.92, sit=1.0, legs_hidden=False)
T_TV = w(54, 0.25)
dk = [K(t0, "sit", "neutral", **DN, head_turn=-0.15, pupil_x=-0.4, pupil_y=-0.5),
      K(w(51), None, "sad", head_tilt=6, pupil_x=-0.7, pupil_y=0.2),
      K(w(53), "reach_pocket", "neutral", dur=0.2, head_tilt=0, pupil_x=0.0, pupil_y=0.6),
      K(T_TV, "hold_tv", "neutral", dur=0.14, ease="back", prop_mid="time_tv", pupil_y=0.5),
      K(w(57), None, "sad_smile", prop_mid="time_tv_on", pupil_y=0.55),
      K(w(61), None, "teary", pupil_y=0.55)]
nk = [K(t0, "lie", "sleep", x=430, y=1300, s=0.8, zzz=1.0)]
tv_pos = lambda t: (DN["x"], DN["y"] + (-157) * DN["s"])
shots.append(Shot("s04_night_tv", t0, t1, tod="night", set_kw=dict(closet_open=True),
                  cams=[Cam(t0, 1.04, 540, 1180), Cam(w(52), 1.1, 560, 1180), Cam(w(57), 1.55, 760, 1250),
                        Cam(w(61), 1.65, 790, 1300), Cam(t1, 2.6, DN["x"], 1360, "cubic")],
                  actors=[ActorTrack(nobi, nk, z=1, seed=3), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(0, set_tv_time), (8, sparkle(DN["x"], 1330, T_TV, 34, col=(0.8, 0.95, 1.0)))],
                  overlays=[tv_glow(tv_pos, w(57), 0.5)], trans_in="tear_slide_lr"))
D.sfx += [{"time": T_TV, "type": "chime", "gain": 0.35}, {"time": w(57), "type": "pop", "gain": 0.35},
          {"time": w(62), "type": "whoosh", "gain": 0.55}]

# ---------------------------------------------------------------------------
# S5 FLASHBACK: crying alone by the closet (w65-75)
# ---------------------------------------------------------------------------
t0, t1 = w(65, -0.1), w(76, -0.1)
DF = dict(x=780, y=1470, s=0.95)
dk = [K(t0, "sit", "cry", **DF, head_turn=0.0, pupil_y=0.3, tears=0.6),
      K(w(68), None, None, head_tilt=-5, tears=0.8),
      K(w(71), "wipe_tears", "wail", dur=0.18),
      K(w(74), "sit", "cry", dur=0.25, tears=1.0, head_tilt=4)]
shots.append(Shot("s05_flash_cry", t0, t1, tod="day", set_kw=dict(closet_open=True), flashback=0.8,
                  cams=[Cam(t0, 1.55, 800, 1150), Cam(t1, 1.7, 790, 1150)],
                  actors=[ActorTrack(dora, dk, z=2, seed=7)], trans_in="iris_portal", trans_dur=0.5))
D.sfx += [{"time": t0, "type": "boom", "gain": 0.4}]

# ---------------------------------------------------------------------------
# S6 FLASHBACK: little Nobita breaks his only dorayaki in half (w76-89)
# ---------------------------------------------------------------------------
t0, t1 = w(76, -0.1), w(90, -0.1)
T_BREAK = w(84, -0.05)
T_GIVE = w(84, 0.45)
nk = [K(t0, "stand", "sad", x=-160, y=1500, s=0.9, head_turn=0.4, pupil_x=0.8),
      K(t0 + 0.05, "stand", "sad", dur=1.25, gait="walk", ease="linear", x=400, walk_steps=4),
      K(w(79, -0.1), "sit", "sad_smile", dur=0.22, x=400, y=1500, head_turn=0.4, pupil_x=0.8),
      K(w(79, 0.2), "break_hold", None, dur=0.18, ease="back", pupil_x=0.1, pupil_y=0.6),
      K(T_BREAK, "break_apart", "smile", dur=0.1, ease="cubic"),
      K(T_GIVE, "offer_r", "sad_smile", dur=0.22, **LOOK_D),
      K(w(85, -0.05), "hold_own_half", "talk_soft", dur=0.25, head_turn=0.45, pupil_x=0.8)]
dk = [K(t0, "sit", "cry", **DF, tears=1.0, head_tilt=4, pupil_y=0.3),
      K(w(78, 0.4), None, "teary", tears=0.8, head_turn=-0.3, pupil_x=-0.8),
      K(T_GIVE + 0.2, "receive_half", "teary", dur=0.25, tears=0.6, head_turn=-0.3, pupil_x=-0.7),
      K(w(85, -0.05), "hold_half", None, dur=0.3),
      K(w(87), None, "sad_smile", tears=0.35, shine=1.0),
      K(w(89), None, "joy_closed", tears=0.25, dur=0.3)]
shots.append(Shot("s06_flash_share", t0, t1, tod="day", set_kw=dict(closet_open=True), flashback=0.8,
                  cams=[Cam(t0, 1.7, 790, 1150), Cam(w(78, 0.3), 1.12, 600, 1180), Cam(w(85), 1.18, 590, 1170),
                        Cam(t1, 1.32, 600, 1160)],
                  actors=[ActorTrack(nobi, nk, z=1, seed=11, talk=[(w(85), we(89))]), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(9, crumbs(400, 1295, T_BREAK, seed=8)), (9, sparkle(860, 860, w(89), 26))],
                  trans_in=None))
D.sfx += [{"time": T_BREAK, "type": "paper_rustle", "gain": 0.7}, {"time": T_BREAK, "type": "pop", "gain": 0.45},
          {"time": w(89), "type": "chime", "gain": 0.3}]

# ---------------------------------------------------------------------------
# S7 PRESENT: Doraemon froze -> he was losing on purpose (w90-103)
# ---------------------------------------------------------------------------
t0, t1 = w(90, -0.1), w(104, -0.1)
dk = [K(t0, "hold_tv", "neutral", **DN, prop_mid="time_tv_on", pupil_y=0.5, tears=0.0),
      K(w(91), None, "shock", dur=0.06),
      K(w(92, 0.2), None, "surprised", dur=0.35, head_turn=-0.65, pupil_x=-1.0, pupil_y=0.2),
      K(w(95), None, "teary", dur=0.3),
      K(w(99), None, "cry", dur=0.9, tears=0.7, sob=0.0),
      K(w(102), None, "cry", dur=0.5, tears=1.0, sob=0.4)]
nk = [K(t0, "lie", "sleep", x=430, y=1300, s=0.8, zzz=1.0)]
shots.append(Shot("s07_froze", t0, t1, tod="night", set_kw=dict(closet_open=True),
                  cams=[Cam(t0, 1.15, 640, 1220), Cam(w(92), 1.15, 620, 1220), Cam(w(98), 1.4, 720, 1180),
                        Cam(t1, 2.05, 790, 1110)],
                  actors=[ActorTrack(nobi, nk, z=1, seed=3), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(0, set_tv_time)],
                  overlays=[tv_glow(tv_pos, t0 - 1, 0.45), exclaim(DN["x"] + 150, 1040, w(91))],
                  shakes=[(w(91), 10)], trans_in="split", trans_dur=0.5))
D.sfx += [{"time": w(91), "type": "boom", "gain": 0.7}, {"time": w(99), "type": "heartbeat", "gain": 0.6},
          {"time": w(102), "type": "heartbeat", "gain": 0.5}]

# ---------------------------------------------------------------------------
# S8 NEXT EVENING: Doraemon wins, breaks it, gives the bigger piece (w104-136)
# ---------------------------------------------------------------------------
t0, t1 = w(104, -0.1), DUR + 0.1
T_GRAB = w(115, 0.05)
T_SPLIT = w(120, -0.05)
T_HAND = w(122, 0.1)
T_PASS = w(124, 0.1)
nk = [K(t0, "rps_ready", "determined", **NOBI_SEAT, **LOOK_D)]
nk += rps_pumps([w(105), w(106)])
nk += [K(w(108), "rps_scissors", "smile", dur=0.08, ease="cubic"),
       K(w(111, 0.3), "sit_table", "sad_smile", dur=0.3, **LOOK_D),
       K(w(116), None, "smile", pupil_x=0.6, pupil_y=0.4),
       K(T_HAND + 0.15, None, "shock", dur=0.08, **LOOK_D),
       K(T_PASS, "receive_big", "surprised", dur=0.2),
       K(w(124, 0.3), "hold_big", "teary", dur=0.3, shine=1.0, pupil_x=0.7),
       K(w(125, 0.1), None, "joy_closed", dur=0.3, blush=0.8),
       K(w(127, 0.1), "hold_half_eat", "eat", dur=0.25),
       K(w(129), None, "laugh", dur=0.06),
       K(w(130), None, "eat", dur=0.06),
       K(w(132), "rps_ready", "happy", dur=0.18, ease="back", **LOOK_D),
       K(w(134), "rps_pump", None, dur=0.08), K(w(134, 0.17), "rps_ready", None, dur=0.1),
       K(w(135), "rps_pump", None, dur=0.08), K(w(135, 0.17), "rps_ready", None, dur=0.1),
       K(w(136), "rps_pump", "laugh", dur=0.08)]
dk = [K(t0, "rps_ready", "determined", **DORA_SEAT, **LOOK_N)]
dk += rps_pumps([w(105), w(106)])
dk += [K(w(108), "rps_throw", "determined", dur=0.08, ease="cubic"),
       K(w(112), "cheer", "laugh", dur=0.14, ease="back"),
       K(w(113), "sit_table", "sad_smile", dur=0.35, **LOOK_N),
       K(T_GRAB, "break_hold", "smile", dur=0.2, pupil_x=-0.1, pupil_y=0.5),
       K(T_SPLIT, "break_apart", "happy", dur=0.1, ease="cubic"),
       K(T_HAND, "give_l", "sad_smile", dur=0.22, **LOOK_N),
       K(T_PASS, "hold_small", "smile", dur=0.2),
       K(w(125, 0.1), None, "joy_closed", dur=0.3, blush=0.6),
       K(w(127, 0.1), "eat_small", "eat", dur=0.25),
       K(w(129), None, "laugh", dur=0.06),
       K(w(130), None, "eat", dur=0.06),
       K(w(132), "rps_ready", "happy", dur=0.18, ease="back", **LOOK_N, prop_r=None),
       K(w(134), "rps_pump", None, dur=0.08), K(w(134, 0.17), "rps_ready", None, dur=0.1),
       K(w(135), "rps_pump", None, dur=0.08), K(w(135, 0.17), "rps_ready", None, dur=0.1),
       K(w(136), "rps_pump", "laugh", dur=0.08)]
shots.append(Shot("s08_bigger_piece", t0, t1, tod="sunset",
                  cams=[Cam(t0, 1.0, 540, 1150), Cam(w(108, -0.01), 1.04, 540, 1150, "linear"),
                        Cam(w(108), 1.38, 545, 1080, "linear"), Cam(w(111, 0.2), 1.38, 545, 1080, "linear"),
                        Cam(w(111, 0.21), 1.06, 540, 1150, "linear"), Cam(T_GRAB, 1.1, 560, 1150),
                        Cam(w(121), 1.38, 600, 1130), Cam(w(126), 1.42, 560, 1120), Cam(w(131), 1.12, 540, 1150),
                        Cam(t1, 1.0, 540, 1150)],
                  actors=[ActorTrack(nobi, nk, z=1, seed=3), ActorTrack(dora, dk, z=2, seed=7)],
                  props=[(5, table_prop(item_until=T_GRAB)), (9, crumbs(772, 1245, T_SPLIT, seed=4)),
                         (9, sparkle(380, 1000, w(125, 0.1), 30))],
                  overlays=[warm_sun(0.32)], shakes=[(w(108, 0.02), 9)], trans_in="tear_slide_lr"))
D.sfx += [{"time": w(t), "type": "pop", "gain": 0.4} for t in (105, 106, 134, 135, 136)]
D.sfx += [{"time": w(108, 0.02), "type": "thump", "gain": 0.7}, {"time": w(112), "type": "pop", "gain": 0.5},
          {"time": T_SPLIT, "type": "paper_rustle", "gain": 0.7}, {"time": T_SPLIT, "type": "pop", "gain": 0.45},
          {"time": w(125, 0.1), "type": "chime", "gain": 0.6}]

D.shots = shots

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip", nargs=2, type=float, default=None)
    ap.add_argument("--out", default=os.path.join(EP_DIR, "out"))
    ap.add_argument("--from", dest="t_from", type=float, default=0.0)
    ap.add_argument("--to", dest="t_to", type=float, default=None)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.check:
        times = [0.4, 2.9, 4.6, 7.0, 9.9, 12.5, 15.0, 17.6, 20.0, 23.0, 26.5, 30.2, 31.9, 33.5, 37.5, 40.3,
                 43.0, 46.0, 48.2, 50.3, 52.0, 54.6]
        print(D.check(os.path.join(a.out, "check_sheet.png"), times, cols=6, thumb_w=280))
    elif a.strip:
        print(D.strip(os.path.join(a.out, f"strip_{a.strip[0]:.1f}.png"), a.strip[0], a.strip[1]))
    else:
        D.render(a.out, t_from=a.t_from, t_to=a.t_to, workers=a.workers, script_path=os.path.abspath(__file__),
                 qa_times=[1.2, 4.6, 9.9, 12.5, 15.0, 17.6, 23.0, 26.5, 31.9, 39.5, 49.8, 54.0])
