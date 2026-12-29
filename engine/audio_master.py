#!/usr/bin/env python3
"""
audio_master.py (V4 — NamanRenders-Calibrated Loud Indie Sad-Song Mix + Dual Masters)
Fixes the quiet robotic sine-wave BGM issue completely:
  - Built-in default BGM is a lush, stereo-wide indie sad-rock / bedroom-pop ballad
    (inspired by sombr - 'back to friends' moody reverb-drenched guitar/bass/drum groove
    + emotional soaring cello/vocal-formant lead melody!) calibrated to NamanRenders's
    exact loudness ratio (-15 dB master, clearly audible under VO, swelling right up in pauses!).
  - Supports `--remux-bgm <song.mp3>` for ANY real trending sad English song (like sombr -
    'back to friends' or a VidIQ vocal track) with identical NamanRenders loudness & ducking!
  - Exports DUAL MASTERS:
      1. SFX-Only Master (Voiceover + Crisp Paper Foley SFX ONLY — for native Shorts/Reels audio)
      2. Full Master (Voiceover + Crisp Paper Foley SFX + Loud Emotional Sidechain-Ducked Song)
"""
import math
import os
import subprocess
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

SR = 44100


def _bandpass(sig: np.ndarray, low: float, high: float, sr: int = SR, order: int = 3) -> np.ndarray:
    nyq = 0.5 * sr
    b, a = butter(order, [max(low / nyq, 0.001), min(high / nyq, 0.99)], btype="band")
    return filtfilt(b, a, sig)


def _lowpass(sig: np.ndarray, cutoff: float, sr: int = SR, order: int = 3) -> np.ndarray:
    nyq = 0.5 * sr
    b, a = butter(order, min(cutoff / nyq, 0.99), btype="low")
    return filtfilt(b, a, sig)


def _highpass(sig: np.ndarray, cutoff: float, sr: int = SR, order: int = 2) -> np.ndarray:
    nyq = 0.5 * sr
    b, a = butter(order, max(cutoff / nyq, 0.001), btype="high")
    return filtfilt(b, a, sig)


# ---------------------------------------------------------------------------
# CRISP TACTILE PAPER FOLEY SFX
# ---------------------------------------------------------------------------
def synth_paper_rip(dur: float = 0.30, seed: int = 11) -> np.ndarray:
    """Crisp multi-layered physical paper tear (initial snap + fibrous rip + flutter)."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0, 1.0, n)
    # Crisp tearing fibers (1.4k-6.5k) + paper body snap (320-1100)
    fibers = _bandpass(noise, 1400, 6800)
    body = _bandpass(noise, 300, 1200)
    env = np.minimum(t / 0.015, 1.0) * np.exp(-t * 9.5)
    # Organic multi-rate rip bursts
    rip_mod = 0.55 + 0.30 * np.sin(2 * np.pi * 42 * t + 0.4) + 0.20 * np.sin(2 * np.pi * 97 * t)
    sig = (fibers * 0.78 + body * 0.42) * env * np.clip(rip_mod, 0.15, 1.2)
    return (sig * 0.62).astype(np.float32)


def synth_paper_rustle(dur: float = 0.16, seed: int = 19) -> np.ndarray:
    """Soft cardstock shuffle for caption strips and prop drops."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0, 1.0, n)
    bp = _bandpass(noise, 1500, 5200)
    env = np.minimum(t / 0.014, 1.0) * np.exp(-t * 18.0)
    return (bp * env * 0.36).astype(np.float32)


def synth_whoosh(dur: float = 0.30, seed: int = 22) -> np.ndarray:
    """Warm paper slide / page turn whoosh."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0, 1.0, n)
    lo = _bandpass(noise, 240, 950)
    hi = _bandpass(noise, 900, 2800)
    blend = np.maximum(0.0, np.sin(np.pi * t / dur))
    sig = (lo * (1.0 - 0.5 * blend) + hi * blend) * (blend ** 1.4)
    return (sig * 0.46).astype(np.float32)


def synth_pop(dur: float = 0.09) -> np.ndarray:
    """Warm paper-cutout prop pop-in."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 480.0 * np.exp(-t * 25.0) + 130.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(t / 0.004, 1.0) * np.exp(-t * 38.0)
    return (np.sin(phase) * env * 0.54).astype(np.float32)


def synth_thump(dur: float = 0.17) -> np.ndarray:
    """Soft comic thump for scolding / toy drop."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 160.0 * np.exp(-t * 17.0) + 52.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(t / 0.005, 1.0) * np.exp(-t * 18.0)
    return (_lowpass(np.sin(phase), 340) * env * 0.65).astype(np.float32)


def synth_boom(dur: float = 0.90) -> np.ndarray:
    """Deep emotional sub-drop for twist / macro eyes."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 86.0 * np.exp(-t * 2.5) + 36.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(t / 0.03, 1.0) * np.exp(-t * 3.4)
    sig = np.sin(phase) + 0.28 * np.sin(2 * phase)
    return (_lowpass(sig, 210) * env * 0.68).astype(np.float32)


def synth_heartbeat(dur: float = 0.68) -> np.ndarray:
    """Intimate double heartbeat pulse."""
    n = int(SR * dur)
    sig = np.zeros(n, dtype=np.float32)
    for offset, gain in [(0.0, 0.60), (0.23, 0.40)]:
        i0 = int(offset * SR)
        seg_n = min(n - i0, int(0.19 * SR))
        t = np.linspace(0, seg_n / SR, seg_n, endpoint=False)
        freq = 76.0 * np.exp(-t * 13.5) + 40.0
        phase = 2 * np.pi * np.cumsum(freq) / SR
        env = np.minimum(t / 0.008, 1.0) * np.exp(-t * 15.0)
        sig[i0 : i0 + seg_n] += (np.sin(phase) * env * gain).astype(np.float32)
    return _lowpass(sig, 180).astype(np.float32)


def synth_chime(dur: float = 1.30, freqs=(523.25, 659.25, 783.99, 1046.50)) -> np.ndarray:
    """Warm golden-hour bell chord swell."""
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float64)
    for idx, f in enumerate(freqs):
        delay = int(idx * 0.06 * SR)
        if delay < n:
            tl = t[: n - delay]
            env = np.minimum(tl / 0.015, 1.0) * np.exp(-tl * 3.0)
            tone = np.sin(2 * np.pi * f * tl) + 0.16 * np.sin(4 * np.pi * f * tl)
            sig[delay:] += tone * env * 0.22
    return _lowpass(sig, 3800).astype(np.float32)


# ---------------------------------------------------------------------------
# v3 DIEGETIC FOLEY (action-synced, reference-style). All return mono float32 at SR.
# ---------------------------------------------------------------------------
def synth_doorbell(dur: float = 1.3) -> np.ndarray:
    """Classic two-tone 'ding-dong'."""
    n = int(SR * dur)
    sig = np.zeros(n, dtype=np.float64)
    for t0, f in ((0.0, 659.25), (0.42, 523.25)):
        i0 = int(t0 * SR)
        tl = np.arange(n - i0) / SR
        env = np.minimum(tl / 0.006, 1.0) * np.exp(-tl * 3.2)
        sig[i0:] += (np.sin(2 * np.pi * f * tl) + 0.35 * np.sin(2 * np.pi * f * 2.76 * tl) * np.exp(-tl * 6)) * env * 0.32
    return sig.astype(np.float32)


def synth_knock(dur: float = 0.6) -> np.ndarray:
    n = int(SR * dur)
    sig = np.zeros(n, dtype=np.float32)
    for t0 in (0.0, 0.17, 0.34):
        k = synth_thump(0.12) * 0.9
        i0 = int(t0 * SR)
        sig[i0:i0 + len(k)] += k[: n - i0]
    return sig


def synth_door_creak(dur: float = 0.9, seed: int = 3) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 180 + 140 * np.sin(np.pi * t / dur) + 25 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    grit = (rng.random(n) < 0.04).astype(np.float64) * rng.normal(0, 1, n)
    sig = _bandpass(saw * 0.6 + grit * 0.5, 300, 2600)
    env = np.minimum(t / 0.05, 1.0) * np.minimum((dur - t) / 0.12, 1.0)
    return (sig * env * 0.30).astype(np.float32)


def synth_glass_crack(dur: float = 0.7, seed: int = 5) -> np.ndarray:
    """Sharp crack + tinkling shards (mirror punch, zig-zag split transition)."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    crack = _bandpass(rng.normal(0, 1, n), 2500, 9000) * np.exp(-t * 40)
    sig = crack * 0.9
    for _ in range(9):
        i0 = int(rng.uniform(0.03, dur * 0.7) * SR)
        f = rng.uniform(2800, 6200)
        tl = np.arange(n - i0) / SR
        sig[i0:] += np.sin(2 * np.pi * f * tl) * np.exp(-tl * rng.uniform(18, 40)) * 0.18
    return (sig * 0.55).astype(np.float32)


def synth_thunder(dur: float = 2.4, seed: int = 8) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    rumble = _lowpass(rng.normal(0, 1, n), 180)
    crack = _bandpass(rng.normal(0, 1, n), 800, 5000) * np.exp(-t * 14)
    mod = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.7 * t + rng.uniform(0, 3)))
    env = np.minimum(t / 0.02, 1.0) * np.exp(-t * 1.4)
    sig = (rumble * 2.2 * mod + crack * 0.5) * env
    return (sig / (np.max(np.abs(sig)) + 1e-9) * 0.6).astype(np.float32)


def synth_step(dur: float = 0.12, seed: int = 2) -> np.ndarray:
    """One soft footstep (schedule several for a walk/run)."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    body = _lowpass(rng.normal(0, 1, n), 900) * np.exp(-t * 45)
    return (body * 0.5 + synth_thump(dur)[:n] * 0.35).astype(np.float32)


def synth_riser(dur: float = 1.4, seed: int = 4) -> np.ndarray:
    """Tension riser into a reveal (rising filtered noise + tone)."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    u = t / dur
    noise = rng.normal(0, 1, n)
    lo = _bandpass(noise, 300, 1500)
    hi = _bandpass(noise, 1500, 7000)
    f = 220 * (2 ** (u * 1.6))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    sig = (lo * (1 - u) + hi * u) * 0.5 + tone * 0.15
    env = u ** 2.2 * np.minimum((dur - t) / 0.03, 1.0)
    return (sig * env * 0.55).astype(np.float32)


def synth_sparkle(dur: float = 0.9) -> np.ndarray:
    """Bright tiny magic twinkle (prop reveal / gift)."""
    return synth_chime(dur, freqs=(1318.5, 1760.0, 2093.0, 2637.0)) * 0.6


# ---------------------------------------------------------------------------
# LUSH INDIE SAD-ROCK / BEDROOM-POP BALLAD SYNTHESIZER (sombr 'back to friends' vibe!)
# ---------------------------------------------------------------------------
def _karplus_strong_pluck(freq: float, dur: float, decay: float = 0.9965, brightness: float = 0.52, seed: int = 1) -> np.ndarray:
    """Physical-modeling plucked indie electric/acoustic guitar string (real warm string harmonics!)."""
    n = int(round(dur * SR))
    period = max(4, int(round(SR / max(30.0, freq))))
    rng = np.random.default_rng(seed)
    # Filtered pink-ish noise burst excites realistic mellow guitar body
    buf = rng.normal(0.0, 1.0, period).astype(np.float64)
    buf = buf - np.mean(buf)
    # Smooth initial burst for warm finger/pick attack
    for _ in range(2):
        buf = 0.5 * buf + 0.5 * np.roll(buf, 1)
    out = np.zeros(n, dtype=np.float64)
    b0 = brightness
    b1 = 1.0 - brightness
    idx = 0
    for i in range(n):
        nxt = (idx + 1) % period
        val = buf[idx]
        out[i] = val
        buf[idx] = decay * (b0 * val + b1 * buf[nxt])
        idx = nxt
    # Gentle attack ramp & tail fade
    att = min(n, int(0.006 * SR))
    if att > 0:
        out[:att] *= np.linspace(0.0, 1.0, att)
    rel = min(n // 3, int(0.18 * SR))
    if rel > 0:
        out[-rel:] *= np.linspace(1.0, 0.0, rel)
    return out


def _synth_indie_kick(dur: float = 0.26) -> np.ndarray:
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    freq = 128.0 * np.exp(-t * 28.0) + 46.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.minimum(t / 0.004, 1.0) * np.exp(-t * 12.0)
    click = np.exp(-t * 140.0) * 0.25
    return _lowpass(np.sin(phase) * env + click, 260)


def _synth_indie_snare(dur: float = 0.24, seed: int = 77) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = _bandpass(rng.normal(0, 1.0, n), 750, 4600)
    body = np.sin(2 * np.pi * (185.0 * np.exp(-t * 14.0) + 125.0) * t)
    env_n = np.minimum(t / 0.004, 1.0) * np.exp(-t * 14.5)
    env_b = np.minimum(t / 0.003, 1.0) * np.exp(-t * 22.0)
    return noise * env_n * 0.42 + body * env_b * 0.28


def _synth_vocal_pad_note(freq: float, dur: float, vibrato_hz: float = 4.8) -> np.ndarray:
    """Velvet dreamy indie vocal-cello choir pad tone (warm, haunting, never harsh)."""
    n = int(round(dur * SR))
    t = np.linspace(0, dur, n, endpoint=False)
    vib = 1.0 + 0.0038 * np.sin(2 * np.pi * vibrato_hz * t) * np.minimum(t / 0.45, 1.0)
    phase = 2 * np.pi * np.cumsum(freq * vib) / SR
    sig = (
        0.68 * np.sin(phase)
        + 0.22 * np.sin(2 * phase)
        + 0.07 * np.sin(3 * phase)
        + 0.03 * np.sin(0.5 * phase)
    )
    att = min(n // 2, int(0.28 * SR))
    rel = min(n // 2, int(0.36 * SR))
    env = np.ones(n, dtype=np.float64)
    if att > 0:
        env[:att] = np.sin(np.linspace(0, np.pi * 0.5, att))
    if rel > 0:
        env[-rel:] = np.cos(np.linspace(0, np.pi * 0.5, rel))
    return _bandpass(sig * env, 200, 1380)


def generate_emotional_felt_piano_bgm(
    duration_s: float,
    twist_time: float = 17.7,
    payoff_time: float = 44.3,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Lush, stereo-wide, loud indie sad-rock / slowed-reverb ballad (inspired by sombr -
    'back to friends' moody minor guitar groove + bass + warm brushed pulse + aching lead).
    Calibrated to hit real trending-song emotional fullness on headphones & phone speakers!
    """
    n = int(round(SR * duration_s))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    bpm = 90.0
    beat = 60.0 / bpm          # 0.6667s
    bar_dur = beat * 4.0       # 2.6667s per chord bar
    num_bars = int(math.ceil(duration_s / bar_dur))

    # Moody melancholic indie chord progressions (Key of E minor / G major — classic sombr sadness!)
    # Each entry: (bass_hz, [guitar_chord_hzs], lead_note_hz)
    prog_intro = [
        (82.41, [164.81, 246.94, 293.66, 369.99, 493.88], 493.88),  # Em9  (B4)
        (65.41, [130.81, 196.00, 246.94, 329.63, 392.00], 440.00),  # Cmaj7 (A4)
        (98.00, [196.00, 246.94, 293.66, 392.00, 493.88], 392.00),  # G6   (G4)
        (73.42, [146.83, 220.00, 293.66, 369.99, 440.00], 369.99),  # Dadd9 (F#4)
    ]
    prog_aching = [
        (65.41, [130.81, 196.00, 246.94, 329.63, 493.88], 523.25),  # Cmaj7 (C5)
        (73.42, [146.83, 220.00, 293.66, 369.99, 440.00], 493.88),  # D6    (B4)
        (82.41, [164.81, 246.94, 329.63, 392.00, 493.88], 392.00),  # Em7   (G4)
        (98.00, [196.00, 246.94, 293.66, 369.99, 493.88], 440.00),  # Gmaj7 (A4)
    ]
    prog_payoff = [
        (65.41, [130.81, 196.00, 246.94, 329.63, 493.88], 587.33),  # Cmaj9 (D5)
        (73.42, [146.83, 220.00, 293.66, 369.99, 493.88], 523.25),  # Dadd11 (C5)
        (98.00, [196.00, 246.94, 293.66, 392.00, 587.33], 493.88),  # Gmaj7 (B4)
        (82.41, [164.81, 246.94, 329.63, 392.00, 587.33], 493.88),  # Em9   (B4)
    ]

    kick = _synth_indie_kick()
    snare = _synth_indie_snare()

    for bi in range(num_bars):
        t0 = bi * bar_dur
        i0 = int(round(t0 * SR))
        i1 = min(n, int(round((bi + 1) * bar_dur * SR)))
        if i1 <= i0:
            break
        seg_n = i1 - i0
        tl = np.linspace(0, seg_n / SR, seg_n, endpoint=False)

        in_hush = (twist_time - 0.4 <= t0 < twist_time + 3.6)
        if t0 < twist_time - 0.4:
            bass_f, chord, lead_f = prog_intro[bi % len(prog_intro)]
            energy = 0.78
        elif t0 < payoff_time:
            bass_f, chord, lead_f = prog_aching[bi % len(prog_aching)]
            energy = 0.46 if in_hush else 0.94
        else:
            bass_f, chord, lead_f = prog_payoff[bi % len(prog_payoff)]
            energy = 1.05

        # 1. Lush Stereo Plucked Indie Electric/Acoustic Guitar Arpeggio + Down-Strum
        # Down-strum on beat 1 (each string slightly staggered 18ms!) + picking pattern on beats 2, 2.5, 3, 4
        for s_idx, f in enumerate(chord):
            st_i = i0 + int(s_idx * 0.020 * SR)
            if st_i < n:
                pl_dur = min(bar_dur * 0.96, (n - st_i) / SR)
                if pl_dur > 0.12:
                    pl = _karplus_strong_pluck(f, pl_dur, decay=0.9968, brightness=0.46, seed=100 + bi * 17 + s_idx)
                    pan = 0.25 + 0.50 * (s_idx / max(1, len(chord) - 1))
                    g_amp = 0.26 * energy
                    left[st_i : st_i + len(pl)] += pl * g_amp * (1.0 - pan * 0.55)
                    right[st_i : st_i + len(pl)] += pl * g_amp * (0.45 + pan * 0.55)

        # Gentle eighth-note indie arpeggio pulse (beats 1.5, 2.0, 2.5, 3.0, 3.5)
        arp_beats = [(1.0, 2), (1.5, 3), (2.0, 4), (2.5, 2), (3.0, 3), (3.5, 1)]
        for b_off, ci in arp_beats:
            p0 = i0 + int(b_off * beat * SR)
            if p0 < n:
                pl_dur = min(1.35, (n - p0) / SR)
                if pl_dur > 0.12:
                    f = chord[ci % len(chord)]
                    pl = _karplus_strong_pluck(f, pl_dur, decay=0.9958, brightness=0.50, seed=500 + bi * 31 + ci)
                    pan = 0.30 if (int(b_off * 2) % 2 == 0) else 0.70
                    g_amp = 0.20 * energy
                    left[p0 : p0 + len(pl)] += pl * g_amp * (1.0 - pan * 0.45)
                    right[p0 : p0 + len(pl)] += pl * g_amp * (0.55 + pan * 0.45)

        # 2. Warm Indie Bass Guitar Groove (deep nostalgic low end!)
        bass_hits = [(0.0, 1.5), (1.5, 1.0), (2.5, 1.4)] if not in_hush else [(0.0, 3.6)]
        for b_off, b_len in bass_hits:
            p0 = i0 + int(b_off * beat * SR)
            bn = min(int(b_len * beat * SR), n - p0)
            if bn > 100:
                tb = np.linspace(0, bn / SR, bn, endpoint=False)
                b_env = np.minimum(tb / 0.015, 1.0) * np.exp(-tb * 1.45)
                b_sig = (
                    0.75 * np.sin(2 * np.pi * bass_f * tb)
                    + 0.25 * np.sin(2 * np.pi * bass_f * 2.0 * tb) * np.exp(-tb * 2.2)
                    + 0.08 * np.sin(2 * np.pi * bass_f * 3.0 * tb) * np.exp(-tb * 4.0)
                ) * b_env * 0.34 * energy
                left[p0 : p0 + bn] += b_sig
                right[p0 : p0 + bn] += b_sig

        # 3. Warm Atmospheric Shoegaze / Felt-String Pad
        pad_l = np.zeros(seg_n, dtype=np.float64)
        pad_r = np.zeros(seg_n, dtype=np.float64)
        for f in chord[:4]:
            pad_l += 0.095 * np.sin(2 * np.pi * f * tl) + 0.025 * np.sin(2 * np.pi * f * 2.002 * tl)
            pad_r += 0.095 * np.sin(2 * np.pi * f * 1.0035 * tl) + 0.025 * np.sin(2 * np.pi * f * 1.998 * tl)
        pfade = np.minimum(tl / 0.30, 1.0) * np.minimum((seg_n / SR - tl) / 0.30, 1.0)
        left[i0:i1] += pad_l * pfade * 0.36 * energy
        right[i0:i1] += pad_r * pfade * 0.36 * energy

        # 4. Soaring Emotional Vocal-Cello Top-Line Melody (plays softly in intro, swells deeply in Act 3-5!)
        if t0 >= 5.0 and not in_hush:
            m_dur = min(bar_dur * 0.88, (n - i0) / SR)
            if m_dur > 0.4:
                mel = _synth_vocal_pad_note(lead_f, m_dur)
                m_amp = (0.18 if t0 < twist_time else 0.32) * energy
                left[i0 : i0 + len(mel)] += mel * m_amp * 0.85
                right[i0 : i0 + len(mel)] += mel * m_amp * 1.05

        # 5. Soft Nostalgic Indie Drum Pulse (kick + warm lo-fi brushed snare — drops out in twist hush!)
        if not in_hush and t0 >= 2.2:
            for kb in (0.0, 2.5):
                p0 = i0 + int(kb * beat * SR)
                kn = min(len(kick), n - p0)
                if kn > 0:
                    k_amp = 0.30 * energy
                    left[p0 : p0 + kn] += kick[:kn] * k_amp
                    right[p0 : p0 + kn] += kick[:kn] * k_amp
            for sb in (1.0, 3.0):
                p0 = i0 + int(sb * beat * SR)
                sn = min(len(snare), n - p0)
                if sn > 0:
                    s_amp = 0.22 * energy
                    left[p0 : p0 + sn] += snare[:sn] * s_amp * 0.92
                    right[p0 : p0 + sn] += snare[:sn] * s_amp * 1.08

    # Lush Stereo Slowed+Reverb Cathedral Shimmer Tail
    rev_l = left.copy()
    rev_r = right.copy()
    for d_ms, decay in [(78, 0.34), (165, 0.28), (285, 0.22), (430, 0.16), (610, 0.10)]:
        sh = int(d_ms * 0.001 * SR)
        if sh < n:
            rev_l[sh:] += right[:-sh] * decay
            rev_r[sh:] += left[:-sh] * decay

    # Subtle indie tape warmth + crisp high roll-off so voiceover cuts cleanly through upper-mids!
    left = np.tanh(_lowpass(rev_l, 4200) * 1.15)
    right = np.tanh(_lowpass(rev_r, 4200) * 1.15)

    t = np.linspace(0, duration_s, n, endpoint=False)
    fade_in = np.minimum(t / 0.55, 1.0)
    fade_out = np.minimum((duration_s - t) / 1.1, 1.0)
    left = left * fade_in * fade_out
    right = right * fade_in * fade_out

    # Normalize to -14.8 dBFS stereo RMS (rich, full, NamanRenders-calibrated music bed!)
    rms = float(np.sqrt(np.mean(0.5 * (left ** 2 + right ** 2)) + 1e-9))
    target_rms = 10 ** (-14.8 / 20.0)
    gain = target_rms / max(1e-6, rms)
    left = np.clip(left * gain, -0.92, 0.92).astype(np.float32)
    right = np.clip(right * gain, -0.92, 0.92).astype(np.float32)
    return left, right


# ---------------------------------------------------------------------------
# VOICEOVER & EXTERNAL SONG LOADING + NAMANRENDERS-CALIBRATED DUAL MIXER
# ---------------------------------------------------------------------------
def load_voiceover_mono(audio_path: str) -> Tuple[np.ndarray, float]:
    """Converts any MP3/WAV/M4A voiceover to 44.1 kHz float32 mono normalized to -15.8 dBFS."""
    tmp_wav = audio_path + ".tmp44k.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-i", audio_path, "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", tmp_wav],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    _, data = wavfile.read(tmp_wav)
    if os.path.exists(tmp_wav):
        os.remove(tmp_wav)
    y = data.astype(np.float32) / 32768.0
    # Slight warm presence EQ (gentle high-pass to clean rumble)
    y = _highpass(y, 85).astype(np.float32)
    active = y[np.abs(y) > 0.012]
    rms = float(np.sqrt(np.mean(active ** 2) + 1e-9)) if len(active) > 100 else float(np.sqrt(np.mean(y ** 2) + 1e-9))
    target_rms = 10 ** (-15.8 / 20.0)
    y = np.clip(y * (target_rms / rms), -0.92, 0.92)
    return y, len(y) / float(SR)


def compute_voice_gate(voice_mono: np.ndarray, fps: int = 30) -> np.ndarray:
    """Per-frame boolean speech-active gate with generous hangover."""
    hop = SR // fps
    n_frames = max(1, int(np.ceil(len(voice_mono) / hop)))
    rms_vals = np.zeros(n_frames, dtype=np.float32)
    for i in range(n_frames):
        s = i * hop
        e = min(len(voice_mono), s + hop * 2)
        seg = voice_mono[s:e]
        rms_vals[i] = float(np.sqrt(np.mean(seg ** 2) + 1e-9)) if len(seg) else 0.0
    db = 20 * np.log10(rms_vals + 1e-9)
    noise_floor = float(np.percentile(db, 12))
    thresh = max(-42.0, noise_floor + 11.0)
    active = db > thresh
    hang = max(3, int(0.24 * fps))
    gated = active.copy()
    for i in range(n_frames):
        if active[i]:
            gated[i : min(n_frames, i + hang)] = True
    return gated


def compute_voice_envelope(voice_mono: np.ndarray, fps: int = 30) -> np.ndarray:
    """Normalized 0..1 per-frame voice energy envelope."""
    hop = SR // fps
    n_frames = max(1, int(np.ceil(len(voice_mono) / hop)))
    env = np.zeros(n_frames, dtype=np.float32)
    for i in range(n_frames):
        s = i * hop
        e = min(len(voice_mono), s + hop)
        seg = voice_mono[s:e]
        env[i] = float(np.sqrt(np.mean(seg ** 2) + 1e-9)) if len(seg) else 0.0
    p95 = float(np.percentile(env, 95)) + 1e-6
    return np.clip(env / p95, 0.0, 1.0)


def load_bgm_stereo(bgm_path: str, duration_s: float, start_offset_s: float = 0.0, target_rms_db: float = -14.8) -> Tuple[np.ndarray, np.ndarray]:
    """Loads any external MP3/WAV/M4A sad English song (e.g. sombr - back to friends) normalized to NamanRenders level."""
    n = int(round(duration_s * SR))
    tmp_wav = bgm_path + ".tmpbgm44k.wav"
    cmd = ["ffmpeg", "-y"]
    if start_offset_s > 0.01:
        cmd.extend(["-ss", f"{start_offset_s:.3f}"])
    cmd.extend(["-i", bgm_path, "-ac", "2", "-ar", str(SR), "-sample_fmt", "s16", tmp_wav])
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    _, data = wavfile.read(tmp_wav)
    if os.path.exists(tmp_wav):
        os.remove(tmp_wav)
    arr = data.astype(np.float32) / 32768.0
    if arr.ndim == 1:
        arr = np.vstack([arr, arr]).T
    l, r = arr[:, 0], arr[:, 1]
    if len(l) < n:
        reps = int(math.ceil(n / max(1, len(l))))
        l = np.tile(l, reps)[:n]
        r = np.tile(r, reps)[:n]
    else:
        l, r = l[:n], r[:n]
    rms = float(np.sqrt(np.mean(0.5 * (l ** 2 + r ** 2)) + 1e-9))
    target_rms = 10 ** (target_rms_db / 20.0)
    gain = min(4.5, target_rms / max(1e-6, rms))
    l = np.clip(l * gain, -0.92, 0.92)
    r = np.clip(r * gain, -0.92, 0.92)
    fi = min(n // 4, int(0.6 * SR))
    fo = min(n // 4, int(1.4 * SR))
    if fi > 0:
        env_i = np.linspace(0.0, 1.0, fi, dtype=np.float32)
        l[:fi] *= env_i
        r[:fi] *= env_i
    if fo > 0:
        env_o = np.linspace(1.0, 0.0, fo, dtype=np.float32)
        l[-fo:] *= env_o
        r[-fo:] *= env_o
    return l.astype(np.float32), r.astype(np.float32)


def export_voice_only_wav(vo_path: str, duration_s: float, out_wav: str) -> str:
    """Exports pure, clean normalized stereo Voiceover-Only WAV (zero BGM, zero SFX) ready for native YouTube Shorts / Instagram Reels music."""
    n = int(round(duration_s * SR))
    vo, _ = load_voiceover_mono(vo_path)
    vo = np.pad(vo, (0, n - len(vo))) if len(vo) < n else vo[:n]
    st = np.vstack([vo, vo]).T
    st = np.nan_to_num(st, nan=0.0, posinf=0.0, neginf=0.0)
    peak = float(np.max(np.abs(st))) + 1e-9
    if peak > 0.94:
        st = st * (0.94 / peak)
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    wavfile.write(out_wav, SR, (st * 32767.0).astype(np.int16))
    return out_wav


def mix_dual_masters(
    duration_s: float,
    sfx_events: List[Dict],
    vo_path: str,
    out_sfx_only_wav: str,
    out_full_master_wav: str,
    rain_windows: Optional[List[Tuple[float, float]]] = None,
    twist_time: float = 17.7,
    payoff_time: float = 44.3,
    custom_bgm_path: Optional[str] = None,
    bgm_offset_s: float = 0.0,
    bgm_duck_gain: float = 0.46,
    bgm_swell_gain: float = 0.96,
) -> Dict[str, str]:
    """
    Produces BOTH SFX-Only Master and NamanRenders-Calibrated Full Master!
    Default duck=0.46 (-6.7 dB relative to -14.8 dB music = loud & lush under narration!)
    and swell=0.96 (soars up audibly in every emotional breath pause just like 1LMe8lTgAsM!).
    """
    n = int(round(duration_s * SR))
    vo, _ = load_voiceover_mono(vo_path)
    vo = np.pad(vo, (0, n - len(vo))) if len(vo) < n else vo[:n]

    sfx_l = np.zeros(n, dtype=np.float32)
    sfx_r = np.zeros(n, dtype=np.float32)
    synth_map = {
        "paper_rip": synth_paper_rip,
        "paper_rustle": synth_paper_rustle,
        "whoosh": synth_whoosh,
        "pop": synth_pop,
        "thump": synth_thump,
        "boom": synth_boom,
        "heartbeat": synth_heartbeat,
        "chime": synth_chime,
        "doorbell": synth_doorbell,
        "knock": synth_knock,
        "door_creak": synth_door_creak,
        "glass_crack": synth_glass_crack,
        "thunder": synth_thunder,
        "step": synth_step,
        "riser": synth_riser,
        "sparkle": synth_sparkle,
    }
    seeded = ("paper_rip", "paper_rustle", "whoosh", "door_creak", "glass_crack", "thunder", "step", "riser")
    for idx, ev in enumerate(sfx_events):
        t_ev = float(ev.get("time", 0.0))
        kind = ev.get("type", "paper_rustle")
        gain = float(ev.get("gain", 0.72))
        pan = float(ev.get("pan", 0.5))
        fn = synth_map.get(kind, synth_paper_rustle)
        clip = fn(seed=31 + idx) if kind in seeded else fn()
        start = int(t_ev * SR)
        if 0 <= start < n:
            end = min(n, start + len(clip))
            seg = clip[: end - start] * gain
            sfx_l[start:end] += seg * (1.0 - pan * 0.35)
            sfx_r[start:end] += seg * (0.65 + pan * 0.35)

    # Gentle atmospheric rain bed during rain scene
    if rain_windows:
        rng = np.random.default_rng(808)
        for r0, r1 in rain_windows:
            i0, i1 = max(0, int(r0 * SR)), min(n, int(r1 * SR))
            if i1 > i0 + 200:
                seg_n = i1 - i0
                raw_l = _bandpass(rng.normal(0, 1.0, seg_n), 500, 4200)
                raw_r = _bandpass(rng.normal(0, 1.0, seg_n), 500, 4200)
                fade = min(seg_n // 4, int(0.5 * SR))
                env = np.ones(seg_n, dtype=np.float32)
                if fade > 0:
                    env[:fade] = np.linspace(0, 1, fade, dtype=np.float32)
                    env[-fade:] = np.linspace(1, 0, fade, dtype=np.float32)
                sfx_l[i0:i1] += (raw_l * env * 0.032).astype(np.float32)
                sfx_r[i0:i1] += (raw_r * env * 0.032).astype(np.float32)

    def _write_stereo(path: str, ch_l: np.ndarray, ch_r: np.ndarray):
        st = np.vstack([ch_l, ch_r]).T
        st = np.nan_to_num(st, nan=0.0, posinf=0.0, neginf=0.0)
        # Soft glue limiter so loud emotional swells stay punchy without harsh digital clipping
        st = np.tanh(st * 1.06) / 1.04
        peak = float(np.max(np.abs(st))) + 1e-9
        if peak > 0.94:
            st = st * (0.94 / peak)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        wavfile.write(path, SR, (st * 32767.0).astype(np.int16))

    # 1. SFX-Only Master (for attaching sombr - 'back to friends' directly inside Shorts/Reels!)
    _write_stereo(out_sfx_only_wav, vo + sfx_l * 0.72, vo + sfx_r * 0.72)

    # 2. Full Master (VO + SFX + Loud NamanRenders-Calibrated Indie Sad Song)
    if custom_bgm_path and os.path.exists(custom_bgm_path):
        bgm_l, bgm_r = load_bgm_stereo(custom_bgm_path, duration_s, start_offset_s=bgm_offset_s, target_rms_db=-14.8)
    else:
        bgm_l, bgm_r = generate_emotional_felt_piano_bgm(duration_s, twist_time=twist_time, payoff_time=payoff_time)
    bgm_l = np.pad(bgm_l, (0, max(0, n - len(bgm_l))))[:n]
    bgm_r = np.pad(bgm_r, (0, max(0, n - len(bgm_r))))[:n]

    win = int(0.10 * SR)
    vo_env = np.sqrt(np.convolve(vo ** 2, np.ones(win, dtype=np.float32) / win, mode="same") + 1e-9)
    duck = np.where(vo_env > 0.022, bgm_duck_gain, bgm_swell_gain).astype(np.float32)
    duck = _lowpass(duck, 2.8).astype(np.float32)
    duck = np.clip(duck, bgm_duck_gain * 0.90, bgm_swell_gain * 1.02)

    _write_stereo(
        out_full_master_wav,
        vo + bgm_l * duck + sfx_l * 0.68,
        vo + bgm_r * duck + sfx_r * 0.68,
    )
    return {"sfx_only_wav": out_sfx_only_wav, "full_master_wav": out_full_master_wav}
