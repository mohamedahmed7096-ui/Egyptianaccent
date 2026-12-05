"""Tidy converted lines for editing: trim edge silence, shorten long pauses, gentle compression,
fade both ends (no clicks), 48 kHz. Optionally join them into one track with gaps.
usage: finish.py <in_dir> <out_dir> [--tempo 1.0] [--join voiceover.wav --gap 0.4]"""
import sys, os, glob, subprocess, json
a = sys.argv; src, out = a[1], a[2]; os.makedirs(out, exist_ok=True)
tempo = float(a[a.index('--tempo')+1]) if '--tempo' in a else 1.0
af = ('highpass=f=70,silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.28:stop_threshold=-45dB,'
      + (f'atempo={tempo},' if tempo != 1.0 else '') +
      'acompressor=threshold=-20dB:ratio=3:attack=5:release=80,afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse')
durs = {}
for f in sorted(glob.glob(f'{src}/[0-9]*.wav')):
    o = f'{out}/{os.path.basename(f)}'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-af', af, '-ar', '48000', o], check=True)
    durs[os.path.basename(f)[:-4]] = round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o])), 3)
json.dump(durs, open(f'{out}/durations.json', 'w'), indent=1); print(json.dumps(durs, indent=1))
if '--join' in a:
    gap = float(a[a.index('--gap')+1]) if '--gap' in a else 0.4; j = a[a.index('--join')+1]
    files = [f'{out}/{k}.wav' for k in durs]; inp = sum([['-i', f] for f in files], [])
    flt = ''.join(f'[{i}:a]apad=pad_dur={gap}[p{i}];' for i in range(len(files))) + ''.join(f'[p{i}]' for i in range(len(files))) + f'concat=n={len(files)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[o]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', flt, '-map', '[o]', '-ar', '48000', j], check=True); print('joined ->', j)
