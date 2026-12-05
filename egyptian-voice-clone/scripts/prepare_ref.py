"""Clean the user's voice sample into ref.wav for voice conversion and report whether it is usable.
usage: prepare_ref.py <recording> <out_dir>"""
import sys, subprocess, json, numpy as np
src, out = sys.argv[1], sys.argv[2]
subprocess.run(['mkdir', '-p', out], check=True)
raw = f'{out}/ref_raw.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-ac', '1', '-ar', '24000', raw], check=True)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', raw, '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
w = 240; d = np.array([20*np.log10(np.sqrt(np.mean(x[i:i+w]**2))+1e-9) for i in range(0, len(x)-w, w)])
voiced = d > -40
first, last = int(np.argmax(voiced)), len(voiced)-int(np.argmax(voiced[::-1]))
speech_s = float(voiced.sum())*0.01
# echo hint: how fast the level falls after each word (dB per 10 ms). Measured on his samples:
# bathroom 0.5, furnished room 1.9. Below 1.0 we warn. Rough, so it is only a hint.
sl = []
for i in range(1, len(d)-12):
    if d[i-1] > -25 and d[i] <= -25:
        seg = d[i:i+12]; sl.append((seg[0]-seg.min())/(np.argmin(seg)+1))
decay_rate = float(np.median(sl)) if sl else 9.9
st, en = max(0, first*0.01-0.1), min(len(x)/24000, last*0.01+0.15)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-ss', f'{st:.2f}', '-to', f'{en:.2f}', '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', f'{out}/ref.wav'], check=True)
warn = []
if speech_s < 8: warn.append(f'only {speech_s:.1f}s of speech: 30-60 s of Egyptian speech gives a closer voice and clearer words')
if decay_rate < 1.0: warn.append(f'sounds echoey (level falls {decay_rate:.1f} dB/10ms after words; a furnished room gives about 2): re-record in a bedroom, not a bathroom/kitchen/empty room')
r = dict(ref=f'{out}/ref.wav', raw=raw, speech_seconds=round(speech_s, 1), echo_decay_db_per_10ms=round(decay_rate, 2), warnings=warn)
json.dump(r, open(f'{out}/ref.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(r, ensure_ascii=False, indent=1))
