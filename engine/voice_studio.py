#!/usr/bin/env python3
"""
voice_studio.py — Local Qwen3-TTS Emotional Voiceover & mlx-whisper Word-Timestamp Sync
Runs via ./bin/voice.sh on Apple Silicon MLX.
Produces:
  - Per-beat emotionally directed WAVs (default speaker: 'aiden', permanent identity)
  - Master concatenated WAV with calibrated storytelling pauses
  - Word-level timestamps (whisper-large-v3-turbo) & auto-chunked 2-4 word caption cues
"""
import argparse
import json
import os
import re
from typing import Dict, List, Optional, Tuple
import numpy as np
import soundfile as sf

MODEL_ID = "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16"
WHISPER_ID = "mlx-community/whisper-large-v3-turbo"
SR = 24000

BASE_PERSONAS = {
    "aiden": (
        "Warm, intimate, grounded young adult male English storyteller, "
        "natural conversational cadence, rich chest resonance, sincere and human."
    ),
    "aiden_snappy": (
        "Energetic, gripping, warm young adult male English storyteller, "
        "brisk punchy YouTube Shorts narration pace, crisp clear diction, "
        "urgent curiosity and heartfelt emotion, tight lively rhythm with no slow dragging."
    ),
    "ryan": (
        "Deep, cinematic, tender male English narrator, soft breathy warmth, "
        "reflective and emotionally resonant."
    ),
}


def _trim_silence(audio: np.ndarray, sr: int = SR, lead_pad: float = 0.04, trail_pad: float = 0.14,
                  thresh: float = 0.006) -> np.ndarray:
    idx = np.where(np.abs(audio) > thresh)[0]
    if len(idx) == 0:
        return audio
    s = max(0, int(idx[0]) - int(sr * lead_pad))
    e = min(len(audio), int(idx[-1]) + int(sr * trail_pad))
    return audio[s:e]


def _tighten_internal_silences(
    audio: np.ndarray,
    sr: int = SR,
    max_gap_s: float = 0.12,
    keep_gap_s: float = 0.075,
    rms_thresh: float = 0.011,
) -> np.ndarray:
    """
    YouTube Shorts jump-cut breath/pause compressor: any internal silence longer than
    max_gap_s is smoothly crossfade-trimmed down to keep_gap_s (zero clicks, zero dead air).
    """
    hop = max(1, int(sr * 0.01))  # 10ms frames
    n_frames = len(audio) // hop
    if n_frames < 10:
        return audio
    rms = np.sqrt(np.mean(audio[: n_frames * hop].reshape(n_frames, hop) ** 2, axis=1) + 1e-12)
    peak_rms = float(np.percentile(rms, 95))
    thr = max(rms_thresh, peak_rms * 0.065)
    silent = rms < thr

    max_frames = max(1, int(round(max_gap_s / 0.01)))
    keep_frames = max(1, int(round(keep_gap_s / 0.01)))
    xfade = int(sr * 0.012)  # 12ms raised-cosine crossfade

    # Find contiguous silent runs strictly inside the clip
    cuts: List[Tuple[int, int]] = []
    i = 0
    while i < n_frames:
        if silent[i]:
            j = i
            while j < n_frames and silent[j]:
                j += 1
            if i > 0 and j < n_frames and (j - i) > max_frames:
                # Keep half of keep_frames on left, half on right; cut the middle
                kl = keep_frames // 2
                kr = keep_frames - kl
                c0 = (i + kl) * hop
                c1 = (j - kr) * hop
                if c1 > c0 + xfade * 2:
                    cuts.append((c0, c1))
            i = j
        else:
            i += 1

    if not cuts:
        return audio

    pieces = []
    prev = 0
    for c0, c1 in cuts:
        pieces.append(audio[prev : c0 + xfade])
        prev = c1 - xfade
    pieces.append(audio[prev:])

    # Stitch with smooth raised-cosine crossfade over xfade samples
    out = pieces[0]
    for nxt in pieces[1:]:
        ol = min(xfade, len(out), len(nxt))
        if ol > 4:
            u = np.linspace(0.0, np.pi, ol, dtype=np.float32)
            w_out = 0.5 * (1.0 + np.cos(u))
            w_in = 1.0 - w_out
            blend = out[-ol:] * w_out + nxt[:ol] * w_in
            out = np.concatenate([out[:-ol], blend, nxt[ol:]])
        else:
            out = np.concatenate([out, nxt])
    return out.astype(np.float32)


def _apply_atempo(audio: np.ndarray, sr: int = SR, tempo: float = 1.0) -> np.ndarray:
    """Pitch-preserving speech tempo calibration via ffmpeg atempo (clean at 1.05-1.18x)."""
    if abs(tempo - 1.0) < 0.005:
        return audio
    import subprocess
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f_in, \
         tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f_out:
        p_in, p_out = f_in.name, f_out.name
    try:
        sf.write(p_in, audio, sr, subtype="FLOAT")
        subprocess.check_call(
            ["ffmpeg", "-v", "error", "-y", "-i", p_in, "-af", f"atempo={tempo:.4f}",
             "-ar", str(sr), "-ac", "1", "-c:a", "pcm_f32le", p_out]
        )
        out, _ = sf.read(p_out, dtype="float32")
        if out.ndim > 1:
            out = out.mean(axis=-1)
        return out.astype(np.float32)
    finally:
        for p in (p_in, p_out):
            if os.path.exists(p):
                os.remove(p)


def synthesize_beats(
    beats: List[Dict],
    out_dir: str,
    speaker: str = "aiden",
    base_persona: Optional[str] = None,
    pacing: str = "classic",
    tempo: Optional[float] = None,
    max_internal_gap: Optional[float] = None,
) -> Dict:
    """
    beats: list of {
      "id": "b01_hook",
      "text": "...",
      "emotion": "playful nostalgic curiosity",
      "pause_after": 0.22,
      "highlight_words": ["LAUGHED", "TROUBLEMAKER"]
    }
    pacing: "classic" (v2 default) | "snappy" (@iamnamang Shorts cadence: tight silence compression,
            brisk tempo ~1.10x, 0.06-0.12s beat gaps, ~185-200 WPM, >=92% speech duty).
    """
    from mlx_audio.tts.utils import load_model

    os.makedirs(out_dir, exist_ok=True)
    seg_dir = os.path.join(out_dir, "segments")
    os.makedirs(seg_dir, exist_ok=True)

    snappy = pacing == "snappy"
    eff_tempo = float(tempo) if tempo is not None else (1.10 if snappy else 1.0)
    eff_max_gap = float(max_internal_gap) if max_internal_gap is not None else (0.12 if snappy else 0.0)
    lead_pad = 0.015 if snappy else 0.04
    trail_pad = 0.035 if snappy else 0.14
    trim_thr = 0.010 if snappy else 0.006

    default_key = f"{speaker}_snappy" if (snappy and f"{speaker}_snappy" in BASE_PERSONAS) else speaker
    persona = base_persona or BASE_PERSONAS.get(default_key, BASE_PERSONAS["aiden"])
    print(f"[voice_studio] Loading {MODEL_ID} (speaker={speaker}, pacing={pacing}, tempo={eff_tempo:.2f}x)...")
    model = load_model(MODEL_ID)

    tracks = []
    manifest = []
    cursor = 0.0

    for idx, b in enumerate(beats):
        bid = b["id"]
        text = b["text"].strip()
        emotion = b.get("emotion", "warm conversational storytelling")
        default_pause = 0.08 if snappy else 0.22
        pause_after = float(b.get("pause_after", default_pause))
        beat_tempo = float(b.get("tempo", eff_tempo))
        instruct = f"{persona} Emotional delivery: {emotion}."
        max_tok = min(3072, max(280, int(len(text.split()) * 28)))

        res = list(
            model.generate_custom_voice(
                text=text,
                speaker=speaker,
                language="English",
                instruct=instruct,
                temperature=0.65,
                top_k=50,
                top_p=0.92,
                repetition_penalty=1.05,
                max_tokens=max_tok,
                verbose=False,
                stream=False,
            )
        )
        raw = res[0].audio
        audio = raw.as_numpy() if hasattr(raw, "as_numpy") else (raw.numpy() if hasattr(raw, "numpy") else np.array(raw, dtype=np.float32))
        if audio.ndim > 1:
            audio = audio.mean(axis=-1)
        audio = _trim_silence(audio.astype(np.float32), SR, lead_pad=lead_pad, trail_pad=trail_pad, thresh=trim_thr)
        if eff_max_gap > 0.01:
            keep_gap = float(b.get("keep_internal_gap", 0.07))
            audio = _tighten_internal_silences(audio, SR, max_gap_s=eff_max_gap, keep_gap_s=keep_gap)
        if abs(beat_tempo - 1.0) >= 0.005:
            audio = _apply_atempo(audio, SR, tempo=beat_tempo)
            audio = _trim_silence(audio, SR, lead_pad=lead_pad, trail_pad=trail_pad, thresh=trim_thr)

        # Gentle 12ms fade in/out to prevent clicks at boundaries
        fade = min(len(audio) // 4, int(0.012 * SR))
        if fade > 0:
            audio[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
            audio[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)

        # Per-segment consistent RMS leveling so quiet emotional lines stay clear
        active = audio[np.abs(audio) > 0.008]
        rms = float(np.sqrt(np.mean(active ** 2) + 1e-9)) if len(active) > 80 else 0.05
        target_rms = float(b.get("target_rms", 0.115))
        audio = np.clip(audio * (target_rms / rms), -0.94, 0.94)

        seg_path = os.path.join(seg_dir, f"{idx+1:02d}_{bid}.wav")
        sf.write(seg_path, audio, SR, subtype="PCM_16")
        dur = len(audio) / float(SR)

        entry = {
            "id": bid,
            "index": idx,
            "text": text,
            "emotion": emotion,
            "start": round(cursor, 3),
            "speech_end": round(cursor + dur, 3),
            "end": round(cursor + dur + pause_after, 3),
            "duration": round(dur, 3),
            "pause_after": round(pause_after, 3),
            "highlight_words": [w.upper() for w in b.get("highlight_words", [])],
            "speaker_role": b.get("speaker_role", "narrator"),
            "wav": seg_path,
        }
        manifest.append(entry)
        tracks.append(audio)
        if pause_after > 0:
            tracks.append(np.zeros(int(round(pause_after * SR)), dtype=np.float32))
        cursor += dur + pause_after
        print(f"  [{idx+1:02d}] {bid}: {entry['start']:.2f}s -> {entry['speech_end']:.2f}s ({dur:.2f}s) | {text[:52]}")

    master = np.concatenate(tracks) if tracks else np.zeros(SR, dtype=np.float32)
    master_path = os.path.join(out_dir, "voiceover_master.wav")
    sf.write(master_path, master, SR, subtype="PCM_16")
    total_dur = len(master) / float(SR)
    print(f"[voice_studio] Master saved: {master_path} ({total_dur:.2f}s)")

    # Run mlx_whisper word-level alignment on master WAV for exact torn-paper caption cues
    words = extract_word_timestamps(master_path)
    captions = build_caption_chunks(manifest, words)

    out_data = {
        "speaker": speaker,
        "master_wav": master_path,
        "duration": round(total_dur, 3),
        "beats": manifest,
        "words": words,
        "captions": captions,
    }
    timing_path = os.path.join(out_dir, "voice_timing.json")
    with open(timing_path, "w", encoding="utf-8") as f:
        json.dump(out_data, f, indent=2)
    print(f"[voice_studio] Timing & {len(captions)} caption cues saved -> {timing_path}")
    return out_data


def extract_word_timestamps(wav_path: str) -> List[Dict]:
    """Extracts exact English word-level timestamps using local mlx_whisper."""
    try:
        import mlx_whisper
        print(f"[voice_studio] Aligning word timestamps with {WHISPER_ID}...")
        res = mlx_whisper.transcribe(
            wav_path,
            path_or_hf_repo=WHISPER_ID,
            language="en",
            word_timestamps=True,
        )
        words = []
        for seg in res.get("segments", []):
            for w in seg.get("words", []):
                tok = str(w.get("word", "")).strip()
                if tok:
                    words.append({
                        "word": tok,
                        "start": round(float(w["start"]), 3),
                        "end": round(float(w["end"]), 3),
                    })
        print(f"[voice_studio] Aligned {len(words)} words via mlx_whisper.")
        return words
    except Exception as e:
        print(f"[voice_studio] Whisper fallback ({e}); using beat-proportional word timing.")
        return []


def _clean_token(w: str) -> str:
    return re.sub(r"[^A-Za-z0-9']", "", w).upper()


def build_caption_chunks(beats: List[Dict], whisper_words: List[Dict], max_words: int = 3, max_chars: int = 20) -> List[Dict]:
    """
    Maps the authoritative script text (zero ASR typos!) onto exact Whisper word timestamps
    per beat, producing snappy 2-3 word torn-paper caption cues with power-word highlights.
    """
    cues: List[Dict] = []
    for b in beats:
        raw_words = b["text"].split()
        if not raw_words:
            continue
        b_start, b_end = float(b["start"]), float(b["speech_end"])
        hl_set = {_clean_token(h) for h in b.get("highlight_words", [])}

        # Filter whisper words falling inside this beat window (with 0.12s tolerance)
        bw = [w for w in whisper_words if w["start"] >= b_start - 0.12 and w["end"] <= b_end + 0.18]

        # Build aligned (word, t0, t1) tuples using script spelling + Whisper times when counts are close
        aligned_words: List[Tuple[str, float, float]] = []
        if bw and abs(len(bw) - len(raw_words)) <= max(2, int(len(raw_words) * 0.25)):
            for i, sw in enumerate(raw_words):
                wi = min(len(bw) - 1, int(round(i * (len(bw) - 1) / max(1, len(raw_words) - 1)))) if len(raw_words) > 1 else 0
                t0 = max(b_start, bw[wi]["start"])
                t1 = min(b_end, bw[wi]["end"])
                if aligned_words and t0 < aligned_words[-1][2]:
                    t0 = aligned_words[-1][2]
                t1 = max(t0 + 0.08, t1)
                aligned_words.append((sw, t0, t1))
            # Stretch last word cleanly to beat speech_end
            if aligned_words:
                lw, lt0, _ = aligned_words[-1]
                aligned_words[-1] = (lw, lt0, max(lt0 + 0.12, b_end))
        else:
            # Character-weight proportional fallback locked to exact beat [b_start, b_end]
            weights = [max(2, len(_clean_token(w))) for w in raw_words]
            tot = float(sum(weights))
            cur = b_start
            span = max(0.25, b_end - b_start)
            for sw, wt in zip(raw_words, weights):
                dt = span * (wt / tot)
                aligned_words.append((sw, cur, cur + dt))
                cur += dt

        # Group into snappy 2-3 word chunks that fit cleanly on 1 line inside torn paper
        chunks: List[List[Tuple[str, float, float]]] = []
        cur_chunk: List[Tuple[str, float, float]] = []
        for item in aligned_words:
            wd = item[0]
            cand = " ".join([x[0] for x in cur_chunk] + [wd])
            ends_clause = bool(cur_chunk) and cur_chunk[-1][0].endswith((",", ".", "?", "!", "—", "..."))
            if cur_chunk and (len(cur_chunk) >= max_words or len(cand) > max_chars or ends_clause):
                chunks.append(cur_chunk)
                cur_chunk = [item]
            else:
                cur_chunk.append(item)
        if cur_chunk:
            # Avoid orphaned 1-word trailing cue when previous chunk has room
            if len(cur_chunk) == 1 and chunks and len(chunks[-1]) <= 2 and len(" ".join([x[0] for x in chunks[-1]] + [cur_chunk[0][0]])) <= max_chars + 4:
                chunks[-1].append(cur_chunk[0])
            else:
                chunks.append(cur_chunk)

        for ch in chunks:
            words_up = [x[0].upper() for x in ch]
            hl = [w for w in words_up if _clean_token(w) in hl_set]
            cues.append({
                "beat_id": b["id"],
                "start": round(ch[0][1], 3),
                "end": round(ch[-1][2], 3),
                "words": words_up,
                "text": " ".join(words_up),
                "highlight": hl[:2],
            })
    return cues


def main():
    ap = argparse.ArgumentParser(description="Generate Qwen3-TTS emotional English voiceover + Whisper timing")
    ap.add_argument("--script-json", required=True, help="JSON file containing {'speaker', 'beats': [...]}")
    ap.add_argument("--out-dir", required=True, help="Output folder for segments, master WAV, and timing JSON")
    ap.add_argument("--speaker", default=None, help="Override Qwen3-TTS speaker (e.g. aiden, ryan)")
    ap.add_argument("--pacing", default=None, choices=["classic", "snappy"], help="Override VO pacing mode")
    ap.add_argument("--tempo", type=float, default=None, help="Override pitch-preserving speech tempo (e.g. 1.10)")
    args = ap.parse_args()

    with open(args.script_json, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    spk = args.speaker or cfg.get("speaker", "aiden")
    pacing = args.pacing or cfg.get("pacing", "classic")
    tempo = args.tempo if args.tempo is not None else cfg.get("tempo", None)
    max_gap = cfg.get("max_internal_gap", None)
    synthesize_beats(
        cfg["beats"],
        args.out_dir,
        speaker=spk,
        base_persona=cfg.get("base_persona"),
        pacing=pacing,
        tempo=tempo,
        max_internal_gap=max_gap,
    )


if __name__ == "__main__":
    main()
