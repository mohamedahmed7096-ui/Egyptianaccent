"""Check every converted line: Whisper transcript vs the script, closeness to the user's voice, loud tails.
usage: qc.py <lines.json> <ref_raw.wav> <dir> [--model large-v3]
Prints a table and writes <dir>/qc.json; lines marked REDO need another take."""
import sys, json, glob, os, re, difflib, subprocess, numpy as np
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder, preprocess_wav
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import device
lines, ref, d = sys.argv[1:4]; wm = sys.argv[sys.argv.index('--model')+1] if '--model' in sys.argv else 'large-v3'
L = [(f'{i:02d}', x) if isinstance(x, str) else (x.get('id', f'{i:02d}'), x['text']) for i, x in enumerate(json.load(open(lines)))]
norm = lambda s: re.sub(r'[^ء-ي ]', '', re.sub('[أإآ]', 'ا', s).replace('ة', 'ه').replace('ى', 'ي'))
norm2 = lambda s: re.sub(r'[ً-ْ]', '', norm(s)).split()
dev = device(); enc = VoiceEncoder('cuda' if dev == 'cuda' else 'cpu'); r = enc.embed_utterance(preprocess_wav(ref))
asr = WhisperModel(wm, device='cuda' if dev == 'cuda' else 'cpu', compute_type='float16' if dev == 'cuda' else 'int8'); rep = []
for i, text in L:
    f = f'{d}/{i}.wav'
    if not os.path.exists(f): rep.append(dict(id=i, missing=True)); continue
    segs, _ = asr.transcribe(f, language='ar', beam_size=5); got = ' '.join(s.text for s in segs).strip()
    match = difflib.SequenceMatcher(None, norm2(text), norm2(got)).ratio()
    sim = float(np.dot(r, enc.embed_utterance(preprocess_wav(f))))
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '24000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    w = 240; db = np.array([20*np.log10(np.sqrt(np.mean(x[j:j+w]**2))+1e-9) for j in range(0, len(x)-w, w)])
    tail = float(db[-15:].max()-np.median(db[db > -50])) if (db > -50).any() else 0
    flag = 'REDO' if match < 0.6 or sim < 0.75 or tail > 3 else ('CHECK' if match < 0.8 else 'ok')
    rep.append(dict(id=i, flag=flag, words=round(match, 2), voice=round(sim, 2), tail_db=round(tail, 1), script=text, heard=got))
    print(f"{i} {flag:5s} words={match:.2f} voice={sim:.2f} tail={tail:+.0f}dB\n   script: {text}\n   heard:  {got}", flush=True)
json.dump(rep, open(f'{d}/qc.json', 'w'), ensure_ascii=False, indent=1)
