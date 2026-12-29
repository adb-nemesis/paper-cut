#!/usr/bin/env python3
"""
toon_director.py — Shot list -> finished frames (camera, z-order, finish, captions, transitions, render).

An episode script builds `Shot`s whose actor keys are anchored to narration WORDS:
    d = Director(episode_dir)
    w = d.w          # w(i, off=0.0) -> start time of word i (+offset)
    d.shots = [Shot(..., actors=[ActorTrack(nobita, [Key(w(2), pose="rps_ready", expr="happy"), ...])])]
    d.render()       # mp4 + QA sheet + cover
"""
from __future__ import annotations

import json
import math
import os
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_master as am  # noqa: E402
import cutout_studio as cs  # noqa: E402
import paper_transitions as pt  # noqa: E402
import watercolor_paper_studio as wps  # noqa: E402
from toon_finish import finish, finish_v3  # noqa: E402
from toon_rig import ActorTrack, cairo, clamp, ease_in_out  # noqa: E402
from toon_sets import paint_set, render_foreground, render_set, render_set_blurred  # noqa: E402

W, H, FPS = 1080, 1920, 30


@dataclass
class Cam:
    t: float
    zoom: float = 1.0
    fx: float = 540.0     # focus point in stage px
    fy: float = 960.0
    ease: str = "inout"


def beat_cams(segs, t_end: float, drift: float = 1.12) -> List["Cam"]:
    """Dynamic Naman-style visual beat camera helper.
    Each segment can be:
      - (t, zoom, fx, fy)                    -> cuts to (zoom, fx, fy), smoothly pushes to zoom * drift
      - (t, zoom, fx, fy, drift_mult)        -> cuts to (zoom, fx, fy), smoothly pushes to zoom * drift_mult
      - (t, z0, fx0, fy0, z1, fx1, fy1)      -> continuous eased pan+zoom travel across the beat
      - (t, z0, fx0, fy0, z1, fx1, fy1, ease)-> continuous travel with custom easing ("inout"|"cubic"|"whip"|"linear")
    """
    cams: List[Cam] = []
    segs = sorted(segs, key=lambda s: s[0])
    for i, sg in enumerate(segs):
        t_next = segs[i + 1][0] if i + 1 < len(segs) else t_end
        t_last = max(sg[0] + 0.01, t_next - 0.002)
        if len(sg) >= 7:
            t, z0, fx0, fy0, z1, fx1, fy1 = sg[:7]
            ease = sg[7] if len(sg) > 7 else "inout"
            cams.append(Cam(t, z0, fx0, fy0, "linear"))
            cams.append(Cam(t_last, z1, fx1, fy1, ease))
        else:
            t, z, fx, fy = sg[:4]
            d = sg[4] if len(sg) > 4 else drift
            cams.append(Cam(t, z, fx, fy, "linear"))
            cams.append(Cam(t_last, z * d, fx, fy, "inout"))
    return cams


@dataclass
class Shot:
    id: str
    t0: float
    t1: float
    tod: str = "day"
    set: str = "room"
    set_kw: Dict[str, Any] = field(default_factory=dict)
    cams: List[Cam] = field(default_factory=list)
    actors: List[ActorTrack] = field(default_factory=list)
    props: List[Tuple[int, Callable]] = field(default_factory=list)      # (z, fn(ctx, t))
    overlays: List[Callable] = field(default_factory=list)               # fn(ctx, t) stage space, above all
    screen_fx: List[Callable] = field(default_factory=list)              # fn(pil_rgba, t) after finish
    shakes: List[Tuple[float, float]] = field(default_factory=list)      # (t, amp)
    trans_in: Optional[str] = "tear_slide_lr"
    trans_dur: Optional[float] = None
    flashback: float = 0.0
    fg: bool = True
    # ---- v3 (ignored by look="v2" except where noted) ----
    bg_blur: float = 0.0                                                  # background depth-of-field (stage px)
    strip: Optional[List[Tuple[str, Dict[str, Any]]]] = None              # wide panning stage: [(set, kw), ...]
    bg_layers: List[Callable] = field(default_factory=list)               # fn(ctx, t) after set, before actors
    fg_layers: List[Tuple[float, Callable]] = field(default_factory=list) # (parallax, fn(ctx, t)) after actors
    shade: Optional[float] = None                                         # override character key-light shading
    finish_kw: Dict[str, Any] = field(default_factory=dict)               # per-shot finish overrides
    cam_float: float = 1.0                                                # subtle organic 30fps camera life in v3
    alive: float = 1.0                                                    # continuous 30fps character life in v3

    @property
    def stage_w(self) -> float:
        return W * len(self.strip) if self.strip else W


class Director:
    def __init__(self, ep_dir: str, hook_text: str = "", slug: str = "episode", look: str = "v2",
                 hook_tag: str = "", audio_dir: str = "audio"):
        self.ep_dir = ep_dir
        self.slug = slug
        self.hook_text = hook_text
        self.hook_tag = hook_tag
        self.look = look
        self.v3 = look == "v3"
        ad = os.path.join(ep_dir, audio_dir) if not os.path.isabs(audio_dir) else audio_dir
        with open(os.path.join(ad, "voice_timing.json"), "r", encoding="utf-8") as f:
            self.vt = json.load(f)
        self.words = self.vt["words"]
        self.duration = float(self.vt["duration"])
        self.cues = wps.build_karaoke_cues(self.words, max_words_per_strip=3)
        self.shots: List[Shot] = []
        self.sfx: List[Dict] = []
        raw_wav = self.vt.get("master_wav", "")
        local_wav = os.path.join(ad, "voiceover_master.wav")
        self.master_wav = raw_wav if (raw_wav and os.path.exists(raw_wav)) else local_wav
        self._env = self._build_env(self.master_wav)

    # ---- timing helpers ----
    def w(self, i: int, off: float = 0.0) -> float:
        i = max(0, min(len(self.words) - 1, i))
        return float(self.words[i]["start"]) + off

    def we(self, i: int, off: float = 0.0) -> float:
        i = max(0, min(len(self.words) - 1, i))
        return float(self.words[i]["end"]) + off

    def _build_env(self, wav_path: str):
        try:
            sr, a = wavfile.read(wav_path)
            a = a.astype(np.float32)
            if a.ndim > 1:
                a = a.mean(axis=1)
            a /= (np.max(np.abs(a)) + 1e-9)
            hop = sr // 100
            n = len(a) // hop
            rms = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1))
            rms /= (np.percentile(rms, 95) + 1e-9)
            self._rms = np.clip(rms, 0, 1.2)
        except Exception:
            self._rms = np.zeros(1)

        def env(t: float) -> float:
            i = int(t * 100)
            if 0 <= i < len(self._rms):
                return float(self._rms[i])
            return 0.0
        return env

    # ---- camera ----
    @staticmethod
    def cam_at(shot: Shot, t: float) -> Tuple[float, float, float]:
        cams = sorted(shot.cams, key=lambda c: c.t) or [Cam(shot.t0)]
        if t <= cams[0].t:
            c = cams[0]
            return c.zoom, c.fx, c.fy
        for a, b in zip(cams, cams[1:]):
            if a.t <= t < b.t:
                u = (t - a.t) / max(1e-3, b.t - a.t)
                if b.ease == "inout":
                    u = ease_in_out(u)
                elif b.ease == "linear":
                    u = clamp(u)
                elif b.ease == "whip":
                    u = 1.0 - (1.0 - clamp(u)) ** 4
                elif b.ease == "back":
                    uu = clamp(u) - 1.0
                    u = 1.0 + 2.1 * uu ** 3 + 1.1 * uu ** 2
                else:
                    u = 1 - (1 - clamp(u)) ** 3
                return a.zoom + (b.zoom - a.zoom) * u, a.fx + (b.fx - a.fx) * u, a.fy + (b.fy - a.fy) * u
        c = cams[-1]
        return c.zoom, c.fx, c.fy

    # ---- render one shot frame (finished, no captions) ----
    def render_shot(self, shot: Shot, t: float, scale: float = 1.0) -> Image.Image:
        ow, oh = int(W * scale), int(H * scale)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, ow, oh)
        ctx = cairo.Context(surf)
        ctx.scale(scale, scale)
        zoom, fx, fy = self.cam_at(shot, t)
        zoom = max(1.0, zoom)
        hw, hh = W / 2 / zoom, H / 2 / zoom
        SW = shot.stage_w if self.v3 else W
        fx = min(max(fx, hw), SW - hw)
        fy = min(max(fy, hh), H - hh)
        sx = sy = 0.0
        if self.v3 and shot.cam_float > 0.01:
            # Subtle organic camera breathing (keeps even held frames alive at 30fps without wobble)
            sx += math.sin(t * 1.45) * 3.0 * shot.cam_float
            sy += math.cos(t * 1.05 + 0.7) * 2.2 * shot.cam_float
        for ts, amp in shot.shakes:
            age = t - ts
            if 0 <= age < 0.4:
                damp = math.exp(-age * 9.0)
                sx += math.sin(age * 70) * amp * damp
                sy += math.cos(age * 53) * amp * 0.6 * damp
        ctx.save()
        ctx.translate(W / 2 + sx, H / 2 + sy)
        ctx.scale(zoom, zoom)
        ctx.translate(-fx, -fy)
        if self.v3 and shot.strip:
            for i, (nm, kw) in enumerate(shot.strip):
                ctx.save()
                ctx.translate(i * W, 0)
                paint_set(ctx, render_set_blurred(nm, shot.tod, shot.bg_blur, **kw))
                ctx.restore()
        elif self.v3 and shot.bg_blur > 0.05:
            paint_set(ctx, render_set_blurred(shot.set, shot.tod, shot.bg_blur, **shot.set_kw))
        else:
            paint_set(ctx, render_set(shot.set, shot.tod, **shot.set_kw))
        if self.v3:
            for fn in shot.bg_layers:
                fn(ctx, t)
        shade = (shot.shade if shot.shade is not None else 0.0) if self.v3 else 0.0
        items: List[Tuple[int, int, Callable]] = []
        for i, a in enumerate(shot.actors):
            if self.v3:
                items.append((a.z, i, (lambda a=a: a.draw(ctx, t, self._env, shadow=True, shade=shade,
                                                          smooth=True, alive=shot.alive))))
            else:
                items.append((a.z, i, (lambda a=a: a.draw(ctx, t, self._env))))
        for j, (z, fn) in enumerate(shot.props):
            items.append((z, 1000 + j, (lambda fn=fn: fn(ctx, t))))
        for _, _, fn in sorted(items, key=lambda x: (x[0], x[1])):
            fn()
        for fn in shot.overlays:
            fn(ctx, t)
        if self.v3 and shot.fg_layers:
            c0 = sorted(shot.cams, key=lambda c: c.t)[0] if shot.cams else Cam(shot.t0)
            for p, fn in shot.fg_layers:
                ctx.save()
                ctx.translate(-(fx - c0.fx) * (p - 1.0), -(fy - c0.fy) * (p - 1.0) * 0.5)
                fn(ctx, t)
                ctx.restore()
        ctx.restore()
        surf.flush()
        arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape(oh, ow, 4)[:, :, [2, 1, 0]].copy()
        if shot.fg and not (self.v3 and shot.strip):
            fg = render_foreground(shot.tod, shot.set)
            if scale != 1.0:
                fg = fg.resize((ow, oh), Image.BILINEAR)
            base = Image.fromarray(arr, "RGB").convert("RGBA")
            off = int((fx - 540) * 0.25 * scale)
            layer = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
            layer.paste(fg, (-off, 0), fg)
            arr = np.asarray(Image.alpha_composite(base, layer).convert("RGB"))
        # Clean cel v2 picture finish for BOTH v2 and v3 (user rejected embossed paper relief)
        if self.v3 and shot.finish_kw:
            out = finish(arr, tod=shot.tod, flashback=shot.flashback, t=t, **shot.finish_kw)
        else:
            out = finish(arr, tod=shot.tod, flashback=shot.flashback, t=t)
        img = Image.fromarray(out, "RGB")
        if shot.screen_fx:
            rgba = img.convert("RGBA")
            for fn in shot.screen_fx:
                fn(rgba, t)
            img = rgba.convert("RGB")
        return img

    # ---- full frame ----
    def shot_index(self, t: float) -> int:
        for i, s in enumerate(self.shots):
            if s.t0 <= t < s.t1:
                return i
        return len(self.shots) - 1

    def frame(self, t: float, scale: float = 1.0, captions: bool = True) -> Image.Image:
        si = self.shot_index(t)
        shot = self.shots[si]
        img = self.render_shot(shot, t, scale)
        lt = t - shot.t0
        tdur = shot.trans_dur if shot.trans_dur is not None else (0.30 if self.v3 else 0.42)
        if si > 0 and shot.trans_in and lt < tdur:
            prev = self.render_shot(self.shots[si - 1], t, scale)
            img = pt.composite_torn_transition(prev, img, lt / tdur, mode=shot.trans_in, seed=31 + si * 17)
        if not captions:
            return img
        rgba = img.convert("RGBA")
        hook_end = self.shots[0].t1 + 0.3
        if self.hook_text and t < hook_end:
            a = 1.0 if t < hook_end - 0.3 else max(0.0, (hook_end - t) / 0.3)
            if self.v3:
                wps.draw_hook_tape_v3(rgba, self.hook_text, t=t, alpha=a, tag=self.hook_tag)
            else:
                wps.draw_naman_hook_tape(rgba, self.hook_text, t=t, alpha=a)
        for ci, c in enumerate(self.cues):
            if c["start"] - 0.04 <= t <= c["display_end"]:
                if self.v3:
                    wps.draw_karaoke_caption_v3(rgba, items=c["items"], t=t, cue_start=c["start"], cue_index=ci)
                else:
                    wps.draw_karaoke_naman_caption(rgba, items=c["items"], t=t, cue_start=c["start"], cue_index=ci,
                                                   y_ratio=0.748)
                break
        return rgba.convert("RGB")

    # ---- audio ----
    TRANS_SFX = {"dissolve": ("whoosh", 0.35), "whip_lr": ("whoosh", 0.7), "whip_rl": ("whoosh", 0.7),
                 "zigzag_split": ("glass_crack", 0.55), "tb": ("paper_rip", 0.7), "bt": ("paper_rip", 0.7)}

    def build_sfx(self) -> List[Dict]:
        ev = list(self.sfx)
        for i, s in enumerate(self.shots):
            if i > 0 and s.trans_in:
                kind, gain = self.TRANS_SFX.get(s.trans_in, ("paper_rip", 0.7)) if self.v3 else ("paper_rip", 0.7)
                ev.append({"time": max(0.0, s.t0 - 0.03), "type": kind, "gain": gain})
        if not self.v3:   # v3: no per-caption rustle spam (reference keeps the bed clean for VO + foley)
            for c in self.cues:
                ev.append({"time": c["start"], "type": "paper_rustle", "gain": 0.16})
        return ev

    # ---- outputs ----
    def check(self, out_png: str, times: Sequence[float], cols: int = 4, thumb_w: int = 300):
        frames = [(f"{t:.2f}s", self.frame(t)) for t in times]
        cs.build_qa_contact_sheet(frames, out_png, cols=cols, thumb_w=thumb_w)
        return out_png

    def strip(self, out_png: str, t0: float, t1: float, fps: float = 6, cols: int = 6, thumb_w: int = 220):
        n = int((t1 - t0) * fps)
        frames = [(f"{t0 + k / fps:.2f}", self.frame(t0 + k / fps)) for k in range(n)]
        cs.build_qa_contact_sheet(frames, out_png, cols=cols, thumb_w=thumb_w)
        return out_png

    def render(self, out_dir: Optional[str] = None, qa_times: Optional[Sequence[float]] = None, cover_t: float = 1.2,
               t_from: float = 0.0, t_to: Optional[float] = None, workers: int = 1, script_path: Optional[str] = None):
        out_dir = out_dir or os.path.join(self.ep_dir, "out")
        os.makedirs(out_dir, exist_ok=True)
        sfx_wav = os.path.join(out_dir, "audio_sfx_only.wav")
        full_wav = os.path.join(out_dir, "audio_full_master.wav")
        am.mix_dual_masters(duration_s=self.duration, sfx_events=self.build_sfx(), vo_path=self.master_wav,
                            out_sfx_only_wav=sfx_wav, out_full_master_wav=full_wav)
        if os.path.exists(full_wav):
            os.remove(full_wav)
        mp4 = os.path.join(out_dir, f"{self.slug}_sfx_only.mp4")
        t_to = t_to if t_to is not None else self.duration
        total = int(round((t_to - t_from) * FPS))
        qa_times = list(qa_times or [s.t0 + (s.t1 - s.t0) * 0.6 for s in self.shots][:12])
        qa_idx = {int(round((q - t_from) * FPS)): q for q in qa_times}
        qa_frames = []
        writer = cs.FFmpegVideoWriter(mp4, W, H, sfx_wav, fps=FPS, crf=18)
        times = [t_from + fi / FPS for fi in range(total)]
        pool = None
        if workers > 1 and script_path:
            import multiprocessing as mp
            pool = mp.get_context("spawn").Pool(workers, initializer=_worker_init, initargs=(script_path,))
            frames_iter = (Image.frombytes("RGB", (W, H), b) for b in pool.imap(_worker_frame, times, chunksize=4))
        else:
            frames_iter = (self.frame(t) for t in times)
        for fi, fr in enumerate(frames_iter):
            t = times[fi]
            writer.write_frame(fr)
            if fi in qa_idx:
                qa_frames.append((f"{t:.1f}s", fr.copy()))
            if fi % 150 == 0:
                print(f"  [{self.slug}] {fi}/{total} frames", flush=True)
        writer.close()
        if pool is not None:
            pool.close()
            pool.join()
        qa = os.path.join(out_dir, f"{self.slug}_qa_12frame.png")
        if qa_frames:
            cs.build_qa_contact_sheet(qa_frames, qa, cols=4, thumb_w=360)
        cover = os.path.join(out_dir, f"{self.slug}_cover_4k.png")
        self.frame(cover_t, scale=2.0).save(cover)
        print("[done]", mp4, qa, cover)
        return mp4


# ---- multiprocessing workers (spawn-safe) ----
_WD = {}


def _worker_init(script_path: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location("episode_mod", script_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _WD["d"] = mod.D


def _worker_frame(t: float) -> bytes:
    try:
        return _WD["d"].frame(t).tobytes()
    except Exception as exc:
        raise RuntimeError(f"frame t={t:.3f}s failed: {exc!r}") from None
