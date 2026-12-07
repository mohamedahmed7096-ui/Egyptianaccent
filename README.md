# Egyptianaccent

**Egyptian-Arabic (عامية مصرية) voiceovers in your own voice, for free.** A skill for AI coding agents
(Claude Code and any agent that reads `SKILL.md` skills) that turns a script into narration that sounds
Egyptian *and* sounds like you, ready for Reels, TikTok and YouTube.

[العربي تحت ↓](#بالعربي)

## How it works

```
your script (Egyptian spelling)
   → Gemini TTS          speaks it in Egyptian dialect
   → Chatterbox VC       converts the voice to yours, from a short sample of you talking
   → Whisper check       transcribes every line and flags words that came out wrong
   → tidy                trims silences, evens the level, writes durations for your edit
```

Why this chain: Egyptian dialect from open-source TTS still sounds like Modern Standard Arabic or Gulf
Arabic, and direct voice-cloning models lose the dialect. Gemini gets the dialect right; voice
conversion only changes the timbre, so the dialect survives.

## What you need

| | |
|---|---|
| OS | Linux, macOS, Windows (PowerShell or WSL), or Claude Code on the web |
| Tools | `ffmpeg`, and either [`uv`](https://docs.astral.sh/uv/) or Python 3.10–3.12 |
| Disk | ~10 GB (PyTorch + models, downloaded once) |
| Hardware | Any CPU works (about 1 min per sentence); an NVIDIA GPU is used automatically |
| Key | A free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey) |
| Your voice | 30–60 s of you talking in Egyptian, recorded in a quiet furnished room |

## Install

> These steps are for people who have a license from the author. See [License](#license).

Copy the `egyptian-voice-clone` folder into your agent's skills folder:

```bash
git clone https://github.com/mohamedahmed7096-ui/egyptianaccent
cp -r egyptianaccent/egyptian-voice-clone ~/.claude/skills/
```

(Other agents: put the folder wherever your agent loads skills from.)

Give it your Gemini key in **one** of these ways. Do not paste it into a chat or commit it:

- environment variable: `export GEMINI_API_KEY=...` (Windows: `setx GEMINI_API_KEY ...`)
- or a file: `~/.config/egy-voice/gemini_key` containing only the key
- or, in Claude Code on the web: a network secret for `generativelanguage.googleapis.com`
  with header `x-goog-api-key`

Then run setup once:

```bash
python3 ~/.claude/skills/egyptian-voice-clone/scripts/setup.py
```

It builds its own virtual environment in `~/.cache/egy-voice/venv` (nothing is installed system-wide),
checks ffmpeg, and checks that Gemini answers.

## Use

Ask your agent, for example: *"Make a voiceover in my voice for this script"* and attach a voice
recording. The agent runs the steps in [`SKILL.md`](egyptian-voice-clone/SKILL.md), checks every line
and tells you which spots to listen to.

To run it by hand:

```bash
S=~/.claude/skills/egyptian-voice-clone/scripts
PY=~/.cache/egy-voice/venv/bin/python            # Windows: ...\venv\Scripts\python.exe
$PY $S/prepare_ref.py my_voice.m4a work/ref      # clean your sample, warns about echo
$PY $S/gemini_tts.py lines.json work/gem Charon  # lines.json: ["سطر أول", "سطر تاني", ...]
$PY $S/convert.py work/ref/ref.wav work/gem work/me
$PY $S/qc.py lines.json work/ref/ref_raw.wav work/me
$PY $S/finish.py work/me work/final --join work/voiceover.wav --gap 0.4
```

## Tips that matter most

- **Record in a bedroom, not a bathroom.** Echo in the sample ruins the result more than anything else.
  `prepare_ref.py` warns if it hears echo.
- **Write how people talk, not how they write.** Formal or medical phrasing drifts to فصحى or Gulf
  Arabic. Numbers as words: `واحد اتنين تلاتة`.
- **Plain text only.** Gemini TTS reads instructions like "say this in Egyptian" out loud.
- **If one word keeps coming out wrong, reword the sentence** instead of retrying.
- **Free quota:** about 10 lines per day per Gemini model. The script moves through five models
  automatically (≈50 lines a day). Enabling billing in AI Studio removes the limit, at roughly
  US$0.02 for an 80-second reel.

## Limits

- Claude (or any agent) cannot hear: Whisper is a proxy. Always listen to the result.
- Voice conversion sometimes blurs a single word. The check flags most of these.
- It depends on Google's Gemini TTS models and their free tier, which Google can change.

## Credits

[Chatterbox](https://github.com/resemble-ai/chatterbox) (Resemble AI) for voice conversion,
[faster-whisper](https://github.com/SYSTRAN/faster-whisper) for checking,
[Resemblyzer](https://github.com/resemble-ai/Resemblyzer) for voice similarity,
Google Gemini TTS for the Egyptian speech. Each keeps its own license and terms.

## License

**All rights reserved.** This repository is published to be viewed only. Copying, installing, modifying,
selling or redistributing it, in whole or in part, needs written permission. See [LICENSE](LICENSE).

Use it only with your own voice, or with the clear permission of the person whose voice it is.

---

## بالعربي

**تعليق صوتي بالعامية المصرية بصوتك انت، ببلاش.** سكيل لأدوات الذكاء الاصطناعي (Claude Code وأي أداة بتقرا
سكيلات `SKILL.md`) بتاخد السكريبت وتطلعه كلام مصري بصوتك، جاهز للريلز وتيك توك ويوتيوب.

### بيشتغل إزاي

١. **Gemini** بينطق الجمل بلهجة مصرية.
٢. **Chatterbox** بيحول الصوت لصوتك، من تسجيل قصير ليك.
٣. **Whisper** بيسمع كل جملة ويقولك لو كلمة طلعت غلط.
٤. السكريبت بيظبط السكتات ومستوى الصوت، ويكتب مدة كل جملة عشان المونتاج.

### محتاج إيه

- كمبيوتر بأي نظام (ويندوز، ماك، لينكس) أو Claude Code على النت.
- برنامج `ffmpeg`، و Python من 3.10 لـ 3.12 (أو `uv`).
- مساحة حوالي 10 جيجا.
- مفتاح Gemini مجاني من [Google AI Studio](https://aistudio.google.com/apikey).
- تسجيل لصوتك من 30 لـ 60 ثانية وانت بتتكلم مصري، في أوضة هادية فيها عفش (مش الحمام).

### التسطيب

> الخطوات دي للي واخد إذن من صاحب السكيل بس. شوف [الحقوق](#الحقوق).

انسخ فولدر `egyptian-voice-clone` جوه فولدر السكيلات (`~/.claude/skills/` في Claude Code)، وبعدين:

- حط المفتاح في متغير `GEMINI_API_KEY`، أو في ملف `~/.config/egy-voice/gemini_key`.
  ما تلصقوش في الشات وما ترفعوش على جيت هاب.
- شغّل مرة واحدة: `python3 ~/.claude/skills/egyptian-voice-clone/scripts/setup.py`

بعد كده قول للأداة: "اعملي تعليق صوتي بصوتي للسكريبت ده" وابعت تسجيل صوتك.

### أهم النصايح

- سجّل في أوضة نوم، مش في الحمام أو المطبخ: الصدى بيبوظ الصوت أكتر من أي حاجة.
- اكتب زي ما الناس بتتكلم، مش زي ما بتكتب: الكلام الرسمي بيطلع فصحى أو خليجي.
- لو كلمة فضلت تطلع غلط، غيّر صياغة الجملة بدل ما تعيدها.
- الحصة المجانية حوالي 50 جملة في اليوم. لو فعلت الدفع في AI Studio، الريل كله بحوالي ‎$0.02‎.
- استخدمه بصوتك انت بس، أو بصوت حد موافق.

### الحقوق

كل الحقوق محفوظة. ممنوع نسخ السكيل أو تسطيبه أو تعديله أو بيعه أو نشره من غير إذن مكتوب. التفاصيل في [LICENSE](LICENSE).
