---
name: paper-cut-story
description: >-
  Create viral English 2D cartoon storytelling Shorts/Reels/TikToks (1080x1920, 30fps) that look and
  ACT like the NamanRenders reference (youtube.com/shorts/1LMe8lTgAsM & _HCt6xQemTk): clean on-model
  cel characters rigged as vector cutout puppets, hold-and-snap acting synced to every narration word,
  recurring day/sunset/night sets, a soft warm paper finish, torn-paper transitions and red karaoke
  captions. Use whenever the user asks for a paper-cut video, animation reel, Shorts/Reels story, or
  wants 10 viral story ideas to pick from and turn straight into a finished video. Default audio is
  English voiceover + editing SFX only (no BGM) so trending music can be added in-app.
---

# English 2D Paper-Cut Story Studio (`paper-cut-story`) — v2.2 (LOCKED)

The user approved the v2 look and acting ("THIS IS WHAT I WAS EXPECTING"). **Episode 006 is the visual gold standard**, and **Episode 009** is the emotional headcanon story benchmark.
Every new episode must match this pipeline. Do not improvise a different art style, sprite workflow, or finish.

## Studio Root & Commands (Portable Across Devices)
- **Studio Root**: read `~/.gemini/config/skills/paper-cut-story/studio_root.txt` if present (written automatically by `./setup.sh`), otherwise use the active workspace root (`paper-cut` / `animation_reel`).
- **Render Python wrapper**: `./bin/render.sh <script.py> [args...]` (runs `<STUDIO_ROOT>/.venv/bin/python3`)
- **TTS + Whisper wrapper**: `./bin/voice.sh --script-json <script.json> --out-dir <audio_dir>` (auto-detects `$PAPER_CUT_TTS_PYTHON`, `.venv-tts`, or local MLX venv)
- **Gold standard**: `episodes/006-why-nobita-always-lost/` (`render_episode.py`, `script.json`)
- **Golden frames**: `assets/golden/006/` · **Reference frames**: `assets/style_refs/naman_reference/`

## 0. Non-negotiables (read before every episode)

1. **Characters are procedural vector rigs** (`engine/toon_cast.py` + `engine/cast/`). **Never** generate character images or sprite sheets, and never slice generated images into puppets.
2. **Acting is word-synced hold-and-snap**: every key lands on a narration word index; characters hold, then snap within 0.08–0.3 s; they move on stepped 12 fps. No constant sine wobble, and no shot where a character keeps one pose for more than ~3 s while narration describes action.
3. **Clean cel look + light finish** (`toon_finish.finish` defaults). **Never** use `apply_watercolor_paper_finish`, crayon/charcoal styling, or heavy emboss.
4. **Canon Hook, Invented Heart (CRITICAL — references `1LMe8lTgAsM` & `_HCt6xQemTk`):**
   - **Never recite Wikipedia / dry canon lore.** Real canon backstories are often fragmented or cold.
   - Start from **1 universally recognized canon hook or contradiction** (e.g. *Nobita hides zero test papers*, *Doom wears Tony Stark's face and hunts Iron Man*, *Tom never catches Jerry*).
   - Then **INVENT an original, deeply human emotional story ("emotional headcanon")** that doesn't have to be strictly canon! Give the character **ONE aching personal wound** (a lost family, quiet loneliness, hidden sacrifice) and **ONE devastating Warm-vs-Cold contrast** (e.g. *a warm cabin with a father & daughter inside vs. the villain standing outside in pouring rain unable to knock*).
   - Every beat must escalate that **same single wound** around **one hero prop** (a 100-score sheet, a wooden toy mask, a birthday cake), paying off in a gut-punch emotional twist/callback — never bolt an unrelated scene onto the ending. No abstract or "universal mirror" lines.
5. **Same recurring sets**, with time of day (day / sunset / night, flashback = sepia on a day set) carrying the mood.
6. **Minimal VFX** from `engine/toon_fx.py` only (sparkle, crumbs, exclaim, tv_glow, warm_sun, callout ×1–2, rain, snow, light_beam, candle_glow, green_lightning, flash_boom, steam_puff, bump_stars). No clouds, crowds, motes, or speed-line clutter.
7. **Gates are mandatory**: `--check` + `--strip` QA before rendering, `toon_verify.py` after, and `toon_regress.py` after ANY engine edit.
8. **Don't change the locked look without the user's approval.** If the user asks for a style change: make it, run `toon_regress.py`, show before/after, re-save goldens with `--save` only after approval, add a line to the Changelog, and commit.
9. Legacy code (`cutout_rig.py`, `vector_puppet.py`, `vfx_studio.py`) is history. Don't copy from it.

## Locked style constants (source of truth = code; listed here so drift is obvious)

| Area | Locked value |
|---|---|
| Frame | 1080×1920, 30 fps; characters stepped at `STEP_FPS = 12` |
| Line art | warm ink (`INK=(0.16,0.11,0.10)`), `LW = 3.6` at scale 1; static hand-inked wobble 1.3 px |
| Finish | `bloom 0.34 · haze 0.12 · vignette 0.34 · grain 0.03 (fine high-pass) · soften 0.55 · flashback sepia 0.62×` |
| Sets | recurring procedural sets (`room`, `kitchen`, `bean_flat`, `london_street`, `doom_throne`, `latveria_snow`, `doom_wasteland`, `doom_mirrors`, `tony_cabin`) with empty floor from y=1090 |
| Staging | seated-at-table baseline y≈1500 (table at 540,1392); standing baseline y≈1560; caption band y≈1380–1490 is face-free |
| Captions | 2–3 word torn-paper strip at 74.8% Y, live red word; yellow hook tape during shot 1 (`watercolor_paper_studio`) |
| Camera | hook 1.3→1.0 pull-out; in-scene cuts = instant `Cam` jumps; reveal push-in 1.8–2.1× |
| Transitions | scene change `tear_slide_lr/rl` (0.42 s); flashback in `iris_portal` (0.5 s); flashback out `split` (0.5 s) |
| Props | drawn ~1.35× real size; held props sit above the table top |
| Audio | aiden VO + SFX only, max_volume ≤ −1 dB, AAC 44.1k stereo |

---

## Stage 1: 10-idea pitch (always first unless the user already gave a topic)
Pitch 10 numbered English ideas (1-line title + 1-sentence hook), and never repeat an episode in `episodes/`:
1–2 pop-culture / nostalgia emotional reframes · 3–4 untold history / unsung heroes · 5–6 hidden everyday origins ·
7–8 space/science mini-dramas · 9 modern-life mirror · 10 fable/myth reframed, or a custom topic.
**For each idea, name its hero prop, its invented emotional twist, and which cast it needs.** Mark ideas whose characters aren't rigged yet ("needs new rig: Shinchan").
Stop and wait for the pick, then run Stages 2–7 end to end.

## Stage 2: scaffold, script, voiceover
1. Scaffold from the locked template:
   `./bin/render.sh engine/new_episode.py <NNN-slug> --title "…" --hook "WHY …?"`
2. Fill `episodes/<ep>/script.json` (the template lists the arc in `_rules`). **125–145 words (about 50–58 s), 8–10 beats**:
   - **Canon Hook + Contradiction** (1–2 beats: iconic trait/question everyone knows) → **Escalating Mystery** (1 beat: *"Why would he do this?"*) → **Invented Emotional Backstory** (2 beats: a warm happy past shattered by ONE loss, anchored to ONE hero prop — does NOT need to be canon!) → **Devastating Warm-vs-Cold Contrast** (2 beats: watching someone else live the happiness stolen from them) → **The Emotional Reframe** (1 beat: *"He wasn't doing X. He was trying to heal/erase Y."*) → **Heartbreaking Action Payoff / Callback** (2 beats: the hero prop returns in a quiet act of grace/sacrifice).
   - **Test every script before TTS**: Ask *"Does every single beat connect to ONE emotional wound? Could you tear up reading just the 10 lines?"* If it reads like a Wikipedia summary or bolts a random ending onto a lore recap, **scrap it and invent a better emotional story.**
   - Every sentence must describe something a puppet can visibly do (unmasks, punches mirror, reaches for window, hugs armor, hands over toy mask).
   - Reference scripts: `episodes/006-why-nobita-always-lost/script.json` (reciprocal devotion), `episodes/009-why-doom-never-removed-his-mask/script.json` (invented emotional headcanon modeled on `_HCt6xQemTk`).
3. Voiceover (aiden voice):
   `./bin/voice.sh --script-json episodes/<ep>/script.json --out-dir episodes/<ep>/audio`
4. Print the staging table: `./bin/render.sh engine/toon_words.py episodes/<ep>` — **check the final words for Whisper end-of-file silence hallucinations** and trim any zero-duration tail tokens past the last spoken word before staging!

## Stage 3: cast and sets (procedural, reusable)
- Existing rigs (`engine/toon_cast.py` + `engine/cast/`): `Doraemon`, `Nobita`, `Tom`, `Jerry`, `OwnerLegs`, `MrBean`, `Teddy`, `DrDoom`, `TonyVictor`, `DoomWife`, `DoomSon`, `YoungVictor`, `LatveriaChild`. For a new character, add a franchise file in `engine/cast/` subclassing `Biped` and register it in `engine/cast/__init__.py` (keep `Doraemon`/`Nobita` untouched so 006 regression stays green):
  palette + geometry (`hip_y`, `sit_drop`, `shoulder`, `l_upper`, `l_fore`, `arm_w`, `neck`, `hand_r_px`),
  `draw_legs` / `draw_torso` / `draw_head` (`_eyes` and `_mouth` must honour every shared expression param), optional `draw_over_head`, `draw_hand`, `draw_lying`,
  and a `poses` dict built on IK targets or explicit FK angles (`arm_l_sh`/`arm_l_el`).
  **Faithful likeness is non-negotiable.** Crop 3–4 official frames of the character and match silhouette, proportions, outfit colours, and face construction.
- Shared expressions: `neutral smile happy laugh joy_closed shy sad sad_smile teary cry wail shock surprised nervous determined eat sleep talk_soft lost`
  (params: `eyes, eye_open, pupil_x/y/s, lid, brow, mouth, tears, blush, sweat, shine, sob`; `pupil_x` and `head_turn` are in screen terms).
- Props: add drawers to `PROPS` in `engine/cast/<franchise>.py` and export via `EXTRA_PROPS`.
- **Validate** every new rig/pose/prop with a pose sheet (`engine/toon_pose_sheet.py`) and inspect with `read_file`. Fix floating necks, elbow kinks, hidden props, and off-model faces before staging.
- Sets: `engine/toon_sets.py` (`room`) and `engine/toon_sets_extra.py` (`kitchen`, `bean_flat`, `london_street`, `doom_throne`, `latveria_snow`, `doom_wasteland`, `doom_mirrors`, `tony_cabin`). Keep ONE layout across `day/sunset/night`, leave an empty floor in the bottom ~45%, and register in `EXTRA_SETS` + `render_extra_foreground`.
  Pre-painted plates are allowed only in clean flat cel style: `register_plate("street", {"day": path, "night": path})`.

## Stage 4: staging and acting (`episodes/<ep>/render_episode.py`)
The template already imports everything. Key API:
```python
D = Director(EP_DIR, hook_text="WHY …?", slug="<slug>"); w, we = D.w, D.we      # w(i, off) = start of word i
K(t, pose=None, expr=None, dur=0.18, ease="inout"|"back"|"cubic"|"linear", gait=None|"walk", **overrides)
beat_pumps([w(6), w(7), w(8)]) · look(head_turn, pupil_x, pupil_y) · table_prop · sparkle · crumbs · exclaim · tv_glow · warm_sun · callout · MemoryTV · rain_overlay · snow_overlay · light_beam · candle_glow · green_lightning · flash_boom · steam_puff · bump_stars
ActorTrack(char, keys, z=1, seed=3, talk=[(w(85), we(89))])
Shot(id, t0, t1, tod, set="room", set_kw={}, cams=[Cam(t, zoom, fx, fy, ease)], actors=[…], props=[(z, fn)], overlays=[fn],
     screen_fx=[fn], shakes=[(t, amp)], trans_in=…, trans_dur=0.42, flashback=0.0)
```
Acting rules:
- **2–4 distinct key poses or expressions per 3 s**, each on the word it illustrates. Hits: `dur 0.08, ease="cubic"`. Pops: `ease="back"`. Emotion: `0.18–0.35`. Walks: `gait="walk", ease="linear", dur ≥ 1.0`, finishing before the next key.
- Eyes sell intent: always aim `head_turn` / `pupil_x/y` at the partner, prop, or window (`look(...)`).
- **The first key of every shot carries the full stance** (`x, y, s, sit, legs_hidden`).
- Held items stay above table tops; keep faces and callouts clear of the caption band (y≈1380–1490), and never place callouts or VFX on faces.
- SFX: `D.sfx += [{"time": w(i), "type": "pop"|"thump"|"boom"|"heartbeat"|"chime"|"paper_rustle"|"whoosh", "gain": …}]` (rips at transitions and caption rustles are automatic).

## Stage 5: mandatory QA gate (before the full render)
```bash
./bin/render.sh episodes/<ep>/render_episode.py --check                     # 22-frame sheet (~5 s)
./bin/render.sh episodes/<ep>/render_episode.py --strip 0 3                 # hook motion strip, 6 fps
./bin/render.sh episodes/<ep>/render_episode.py --strip <twist> <twist+3>   # reveal motion strip
```
Inspect every image with `read_file`, then fix and re-check until all of these hold:
- No wrong stance, no floating necks, no elbow kinks, and no props hidden behind tables or characters.
- Every key prop is readable, and eyes look at the right target.
- Strips show pose changes on the spoken words.
- Grading reads clearly, and no face or callout collides with captions or characters.
- Compare one full-res frame side by side with `assets/style_refs/naman_reference/style_31.jpg` **and** `assets/golden/006/gold_049.8.png`.

## Stage 6: render + verification
```bash
./bin/render.sh episodes/<ep>/render_episode.py --workers 8      # ~1.5 min per 55 s
./bin/render.sh engine/toon_verify.py episodes/<ep>              # specs, decode, loudness, QA+cover, contact sheet
```
`toon_verify` must PASS. Then inspect `out/final_contact_sheet.png`, `out/<slug>_qa_12frame.png`, and `out/<slug>_cover_4k.png` with `read_file`.
Commit the episode: `git add -A && git commit -m "episode <ep>"` (renders, `.mp4`, and `.wav` files are git-ignored). Give clickable `file://` links.

## Audio policy
Default to VO + synced editing SFX only (no BGM), ready for trending music in-app (Original 100% / Added Song 22–28%).
Use `audio_master.mix_dual_masters(custom_bgm_path=…)` only if the user explicitly asks for baked-in music.

## Stage 7: publishing pack
5 high-CTR titles · a description + 1 pinned question · 10 hashtags · 2–3 emotional song suggestions with mixer levels.

## Engine changes protocol
Any edit to `engine/toon_*.py` or `engine/cast/*.py` → `./bin/render.sh engine/toon_regress.py` must PASS (renders 10 frames of 006 and diffs them against `assets/golden/006`).
New reusable helpers go into `toon_fx.py` / `engine/cast/` / `toon_sets_extra.py`, then re-run regression.

## v3 "Naman-grade" pipeline (CANDIDATE — opt-in until the user approves it as the new lock)
Measured gaps vs @iamnamang (6 Shorts): they cut to a fresh framing every **~1.0–2.2 s** (24–53 beats per ~55 s; our v2 009 had 10 shots), their paper relief is **~3× stronger** and fixed to the screen, every actor has a **floor contact shadow**, floors are dressed with small litter, scenes carry **in-world signs**, and memories pop up as **PiP polaroid cards**. Enable everything with one flag:
```python
D = Director(EP_DIR, hook_text="WHY …?", slug="…", look="v3", hook_tag="MARVEL HEADCANON")
from toon_director import beat_cams
Shot(..., cams=beat_cams([(t, zoom, fx, fy[, drift]), ...], t_end),   # instant re-framings + slow push
     bg_blur=2.5,                       # background depth-of-field on close-ups
     bg_layers=[sign_plate("KAZAMA", x, y), floor_litter(kind="paper"|"pebble"|"leaf"|"toys"), sun_disk(), plane_cross()],
     fg_layers=[(1.3, fg_doorframe("left"|"right", t_from=…)), (1.25, fg_plant()), (1.2, fg_railing())],
     strip=[("london_street", {}), ("bean_flat", {})],   # wide stage -> real horizontal tracking pans (fx up to 2160)
                                        # seams between sets are hard cuts: hide them behind fg_doorframe(x=1080-60)
     trans_in="whip_lr"|"whip_rl"|"dissolve"|"zigzag_split"|"tb"|"bt"|"tear_slide_lr"|"iris_portal"|"split")
K(t, "kneel", ..., ease="dissolve", dur=0.2)   # pose cross-dissolve for big stance changes (stand -> kneel)
```
v3 staging rules (in addition to Stage 4):
- **Beat cadence**: a new framing every 1.2–2.2 s (target 26–36 beats per 55 s). Inside one location, cut between wide / medium / close / insert with `beat_cams` instead of holding one wide.
- **Every scene gets at least one insert** (hero prop, hands, face, window, sign) and the twist gets an extreme close-up (zoom 2.2–2.4 on the face, `shock_ticks`).
- **Ground everything**: contact shadows are automatic; add `floor_litter` to every floor set and `sign_plate`/`citation_tag` where a label tells the story faster than words.
- **Callbacks** use `polaroid_card(mini_scene(char, pose, expr), …)` popped over the live scene, not a new full shot.
- **One in-world line** per episode may use `speech_bubble("Daddy?", …)`; shouts stay `callout`.
- **Foreground occluders** (`fg_doorframe`, `fg_plant`, `fg_railing`) for peeking / exit shots; show them only in the beat that needs them (`t_from`).
- **Foley over rustle**: v3 drops the per-caption rustle; schedule action foley on the word: `doorbell knock door_creak glass_crack thunder step riser sparkle` (+ v2 `pop thump boom heartbeat chime whoosh paper_rustle`). Transition sounds are automatic (rip / whoosh / glass crack).
- QA: same gates; additionally run `--strip` across every insert and the twist, and compare one frame side by side with a real reference frame (`ffmpeg -ss T -i ref.mp4 -frames:v 1`), never from memory.

## Engine map
- `engine/toon_rig.py`: cairo primitives, tears and blush, 2-bone IK, `Key` / `ActorTrack` (hold-and-snap, 12 fps stepping, blink, breath, talk, walk, sob)
- `engine/toon_cast.py` + `engine/cast/`: `Biped`, `Doraemon`, `Nobita`, `Tom`, `Jerry`, `OwnerLegs`, `MrBean`, `Teddy`, `DrDoom`, `TonyVictor`, `DoomWife`, `DoomSon`, `YoungVictor`, `LatveriaChild`, `PROPS`, `CAST`
- `engine/toon_sets.py` + `engine/toon_sets_extra.py`: recurring procedural sets (`room`, `kitchen`, `bean_flat`, `london_street`, `doom_throne`, `latveria_snow`, `doom_wasteland`, `doom_mirrors`, `tony_cabin`), `register_plate`, blurred foreground props
- `engine/toon_finish.py`: the locked light finish
- `engine/toon_fx.py`: shared key helpers + minimal story VFX + `MemoryTV`
- `engine/toon_director.py`: `Director` / `Shot` / `Cam`, captions, transitions, SFX, check/strip, parallel render
- Tools: `new_episode.py`, `toon_words.py`, `toon_pose_sheet.py`, `toon_verify.py`, `toon_regress.py`
- Wrappers: `bin/render.sh`, `bin/voice.sh`, `setup.sh`
- Template: `templates/episode_template/` · Reused: `voice_studio.py`, `audio_master.py`, `paper_transitions.py`, captions/hook in `watercolor_paper_studio.py`, `cutout_studio.FFmpegVideoWriter`

## Changelog
- **v3.0-candidate (2026-12-29)**: forensic comparison against 6 real @iamnamang Shorts (frames extracted with ffmpeg, side-by-side with our 006 on the same night-room scene). Added the opt-in `look="v3"` pipeline (cold-press emboss finish, contact shadows, key-light shading, background DOF, stable textured captions, masking-tape hook + tag, wide-strip pans + parallax fg layers, dissolve/whip/zig-zag transitions, PiP/sign/citation/shock/sound-ring/drop-bounce/plane/litter/light-shaft FX, diegetic foley) and `beat_cams()` pacing. Proof cut: `episodes/009-…/render_episode_v3.py` (~32 beats vs 10). v2 regression still PASSES; goldens untouched pending approval.
- **v2.2 (2026-12-25)**: locked the **"Canon Hook, Invented Heart"** storytelling rule (modeled on `_HCt6xQemTk` + `1LMe8lTgAsM`); rewrote Dr. Doom (009) around Tony's face / lost family / wooden toy mask / rainy cabin window / "Daddy?" twist; added portable wrappers (`bin/render.sh`, `bin/voice.sh`, `setup.sh`) for clean multi-device setup.
- **v2.1 (2026-12-25)**: added modular procedural casts (`engine/cast/`: Tom & Jerry, Mr. Bean & Teddy, Dr. Doom) and 5 recurring procedural sets (`engine/toon_sets_extra.py`) for episodes 007–009.
- **v2 (2026-12-25)**: procedural rigs + word-synced acting + light finish. Episode 006 approved as visual gold standard.
