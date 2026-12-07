---
name: egyptian-voice-clone
description: Make an Egyptian colloquial (عامية مصرية) voiceover in the user's OWN voice, free - Gemini TTS speaks the Egyptian lines, Chatterbox VC turns them into the user's voice, Whisper checks every line. Use whenever the user wants a voiceover, narration, فويس أوفر, تعليق صوتي or a reel/video "بصوتي", or asks to clone his voice for Egyptian Arabic. Works on Linux, macOS, Windows and Claude Code cloud. Needs a clean voice sample from the user each session and a free Gemini API key (env var, key file, or cloud network secret).
---

# Egyptian voiceover in the user's own voice

Pipeline the user approved after rejecting the alternatives (VoiceTut-TTS clone "not Egyptian", NAMAA-Egyptian-TTS clone "bad sample", edge-tts + VC): **Gemini TTS (Egyptian, voice `Charon`) → Chatterbox VC (user's timbre) → Whisper QC → tidy**. Runs on CPU (or a GPU if there is one) on any machine. Scripts are in `scripts/` next to this file; call them by absolute path. Work in a scratch folder, one per project.

## 0. Setup (once per machine or cloud session, a few minutes the first time)

Works on Linux, macOS, Windows (PowerShell or WSL) and Claude Code cloud. Needs `ffmpeg` and either `uv` or Python 3.10-3.12.

```bash
python3 <skill>/scripts/setup.py       # venv at ~/.cache/egy-voice/venv, checks ffmpeg and Gemini
PY=~/.cache/egy-voice/venv/bin/python  # Windows: %USERPROFILE%\.cache\egy-voice\venv\Scripts\python.exe
```
Run every other script with `$PY`. Models run on an NVIDIA GPU when there is one, otherwise CPU; `EGY_DEVICE=cpu|cuda|mps` overrides (on a Mac, try `mps` and fall back to `cpu` if Chatterbox errors).

**Gemini key** (free at https://aistudio.google.com/apikey). The scripts look, in order, for `GEMINI_API_KEY` or `GOOGLE_API_KEY`, then the file `~/.config/egy-voice/gemini_key`. In Claude Code cloud neither is needed when the environment has a network secret for `generativelanguage.googleapis.com` with header `x-goog-api-key` (the user adds it: environment settings → network secrets; the in-chat credential form cannot, it only sends `Authorization: Bearer`). If setup prints `gemini NOT reachable`, tell the user these options. Never ask for the key in the chat and never write it into the project.

## 1. Voice sample → `ref.wav`

The sample is not kept between sessions: ask for it each time ("ابعتلي تسجيل صوتك"). What makes or breaks the result is the room: his first sample was recorded in a bathroom and the echo ruined every method.

Ask for: 30-60 s, Egyptian colloquial, furnished quiet room (bedroom, in front of an open wardrobe), phone ~20 cm away, AC/fan off. A short clean clip (~4 s) already worked well (similarity 0.89); longer is better for words with غ/ق.

```bash
$PY <skill>/scripts/prepare_ref.py <upload.m4a> <work>/ref
```
Read the warnings it prints (short sample, echo) and pass them on in one line. Do not block on them.

## 2. Write the lines

One JSON list of short lines (one idea each, 4-14 words), Egyptian spelling the way it is said:
- Numbers as words (`واحد اتنين تلاتة`, `اتنين مليون`); `arabic-voice-ready` skill can normalise.
- **Plain text only.** No "say this in Egyptian…" prefix and no system instruction: Gemini TTS reads any instruction aloud, and `systemInstruction` is rejected for these models. It picks up the dialect from the Egyptian words.
- Keep the caption text identical to the spoken line; if you reword a line to fix pronunciation, update the caption.

## 3. Generate (Gemini) → convert (his voice) → check

```bash
$PY <skill>/scripts/gemini_tts.py <work>/lines.json <work>/gem Charon
$PY <skill>/scripts/convert.py <work>/ref/ref.wav <work>/gem <work>/me
$PY <skill>/scripts/qc.py <work>/lines.json <work>/ref/ref_raw.wav <work>/me
```

- `gemini_tts.py` resumes (skips existing files), waits out per-minute limits, and moves to the next model when one hits its **daily free quota (10 requests/day per model)**: `gemini-3.8-flash-tts → gemini-3.8-flash-lite-tts → gemini-3.1-flash-tts-preview → gemini-2.5-pro-preview-tts → gemini-2.5-flash-preview-tts` (override with `GEM_MODELS`). ~50 free lines a day in total. The two 3.8 models carry the dialect best; the user heard lines from `gemini-2.5-flash-preview-tts` as فصحى, so it comes last; tell the user which lines came from a 2.5 model (see `models.json`). If all are spent, say so; billing in AI Studio removes the limit (about US$0.02 per 80-second reel).
- It also cuts the **~170 ms noise burst gemini-3.8 appends to every clip**, the "weird sound at the end of each sentence" the user heard. The cut only fires when the tail is 8 dB louder than the speech, so a real last word is kept.
- `qc.py` prints, per line, what Whisper heard, word match, voice similarity (cosine vs his sample; 0.82-0.89 is normal), and loud tails. Redo every `REDO` line and look at `CHECK` lines: delete the bad `gem/NN.wav` and/or `me/NN.wav`, reword if Gemini itself said it wrong (e.g. add `انت`, or a shadda/kasra on one word), and rerun steps 3 for those ids (`convert.py ... 05 13`). VC sometimes blurs one word (seen: `دماغية` → `دمارية` with a short sample); rewording around a word that keeps breaking works better than retrying. Fixes that worked:
  - `تنقذ` heard as `تنقص` → `تفرق بين الحياة والموت`
  - `اتصل بالإسعاف` came out `الإسعار` → `كلّم الإسعاف`
  - `احفظ` did not sound Egyptian → `شوف الساعة كام لما…`
  - formal `دوخة وعدم اتزان مفاجئ، أو زغللة` was heard as Gulf, and `دايخ` / `زغللت` blurred after VC → `لو الدنيا لفت بيه فجأة ومش قادر يقف مظبوط، أو مش شايف كويس فجأة`
  - Prefer everyday spoken phrasing over written/medical phrasing: written phrasing is what drifts to فصحى or Gulf.
  If it persists after 2 tries keep the best take and tell the user the timestamp to listen to.
- Whisper is only a proxy: Claude cannot hear. Always send the user a short sample (first line) before doing a whole video, and ask him to listen to the flagged spots.

## 4. Tidy for the edit

```bash
$PY <skill>/scripts/finish.py <work>/me <work>/final [--tempo 1.1] [--join <work>/voiceover.wav --gap 0.4]
```
Trims edge silence, shortens pauses over 0.28 s, light compression, 20/40 ms fades (no clicks), 48 kHz, and writes `durations.json` for timing scenes and captions. `--tempo` speeds up without changing pitch if the reel runs long.

## Mixing it into a video

Keep transition sound effects well under the voice: in the stroke reel, whooshes at 0.35 gain peaked near 0 dBFS, louder than the voice, and landed right after every sentence. Use ~0.1 gain, lowpass ~7 kHz and a limiter on the SFX bus; keep the music bed about 15-17 dB under the converted voice (measured in the pauses) and duck it while he speaks: the user said the music was louder than his voice when it was only 5 dB under. Check the opening too: a 4-second cinematic impact under the first sentence was only ~7 dB under his voice and the user heard it as louder than him; measure every SFX over its full length against the voice it overlaps (not just its first half second), or keep impacts out from under speech. Master the final file to about -14 LUFS for Reels by running loudnorm again after mixing.

## Fallbacks
- No Gemini key: `edge-tts` with `ar-EG-ShakirNeural` (male) or `ar-EG-SalmaNeural`, then the same convert/QC steps (lower similarity ~0.80, less clear).
- Paid, best quality: ElevenLabs voice clone with the `egyptian-tts-narration` skill.
