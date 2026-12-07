"""Egyptian lines with Gemini TTS. Plain text only: these models read any style instruction aloud.
usage: gemini_tts.py <lines.json> <out_dir> [voice]
Key: GEMINI_API_KEY / GOOGLE_API_KEY, or ~/.config/egy-voice/gemini_key, or a proxy that adds it.
lines.json: ["line 1", "line 2", ...] or [{"text": "...", "id": "01"}, ...]
Writes <out_dir>/<id>.wav (24 kHz mono), skips files that exist, cuts the noise burst some models
append at the end, and falls through to the next model when one hits its daily free quota."""
import json, sys, os, base64, subprocess, urllib.request, urllib.error, time, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import gemini_key
KEY = gemini_key()
MODELS = os.environ.get('GEM_MODELS', 'gemini-3.8-flash-tts,gemini-3.8-flash-lite-tts,gemini-3.1-flash-tts-preview,gemini-2.5-pro-preview-tts,gemini-2.5-flash-preview-tts').split(',')
URL = 'https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent'
dead = set()

def call(model, text, voice):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(URL.format(model), data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **({"x-goog-api-key": KEY} if KEY else {})})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    return base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])

def trim_burst(x, sr=24000):
    """Cut a loud noise burst at the very end (gemini-3.8 appends ~170 ms of it after the speech).
    Only cuts when the last <=400 ms come after >=100 ms of silence AND are 8 dB louder than the
    speech itself, so a real short last word is never removed."""
    w = sr//100; d = np.array([20*np.log10(np.sqrt(np.mean(x[i:i+w]**2))+1e-9) for i in range(0, len(x)-w+1, w)])
    voiced = d[d > -40]
    if len(voiced) < 20: return x
    body = np.median(voiced); n = len(d)
    for s0 in range(max(0, n-60), n-10):                 # a silence run starting in the last 600 ms
        if (d[s0:s0+10] <= -45).all():
            e = s0+10
            while e < n and d[e] <= -45: e += 1
            rest = d[e:]
            if 0 < len(rest) <= 40 and np.median(rest[rest > -60] if (rest > -60).any() else rest) > body+8:
                return x[:(s0+3)*w]
    return x

def tts(text, voice):
    for model in MODELS:
        if model in dead: continue
        for attempt in range(6):
            try:
                pcm = call(model, text, voice); return model, pcm
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors='ignore')
                if e.code == 429 and ('per day' in msg or 'PerDay' in msg):
                    print(f'  {model}: daily free quota used up, next model', flush=True); dead.add(model); break
                if e.code == 429:
                    m = re.search(r'retry in ([0-9.]+)s', msg); wait = min(90, float(m.group(1))+1) if m else 30
                    print(f'  {model}: rate limited, waiting {wait:.0f}s', flush=True); time.sleep(wait); continue
                if e.code in (400, 404):
                    print(f'  {model}: HTTP {e.code} {msg[:120]}', flush=True); dead.add(model); break
                time.sleep(10)
            except Exception as e:
                print(f'  {model}: {e}', flush=True); time.sleep(10)
    raise SystemExit('all Gemini TTS models refused (daily quotas?). Try again tomorrow or enable billing in AI Studio.')

lines = json.load(open(sys.argv[1])); out = sys.argv[2]; voice = sys.argv[3] if len(sys.argv) > 3 else 'Charon'
os.makedirs(out, exist_ok=True); log = {}
for i, it in enumerate(lines):
    it = {'text': it, 'id': f'{i:02d}'} if isinstance(it, str) else {'id': f'{i:02d}', **it}
    f = f"{out}/{it['id']}.wav"
    if os.path.exists(f): continue
    model, pcm = tts(it['text'], voice)
    x = trim_burst(np.frombuffer(pcm, np.int16).astype(np.float32)/32768)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', '24000', '-ac', '1', '-i', '-', '-af', 'afade=t=in:d=0.01,areverse,afade=t=in:d=0.04,areverse', f], input=x.tobytes(), check=True)
    log[it['id']] = model; print(f, model, flush=True)
mf = f'{out}/models.json'
old = json.load(open(mf)) if os.path.exists(mf) else {}
old.update(log); json.dump(old, open(mf, 'w'), indent=1)
