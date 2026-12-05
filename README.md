# Egyptianaccent

Claude Code skills for Egyptian-Arabic video voiceovers.

## egyptian-voice-clone

Egyptian colloquial (عامية مصرية) voiceover in your own voice, free:
Gemini TTS speaks the Egyptian lines → Chatterbox VC converts them to your voice →
Whisper checks every line against the script → lines are tidied for editing.

See [`egyptian-voice-clone/SKILL.md`](egyptian-voice-clone/SKILL.md).

Install: copy the `egyptian-voice-clone` folder into `~/.claude/skills/`.
Needs a Gemini API key sent as the `x-goog-api-key` header (in Claude Code cloud: a network secret
for `generativelanguage.googleapis.com`) and a clean voice sample recorded in a quiet, furnished room.
