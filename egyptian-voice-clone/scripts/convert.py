"""Convert each Gemini line to the user's voice with Chatterbox VC.
usage: convert.py <ref.wav> <in_dir> <out_dir> [ids...]"""
import sys, os, glob, torchaudio
from chatterbox.vc import ChatterboxVC
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import device
ref, src, out = sys.argv[1:4]; ids = sys.argv[4:]
os.makedirs(out, exist_ok=True)
m = ChatterboxVC.from_pretrained(device())
files = [f'{src}/{i}.wav' for i in ids] if ids else sorted(glob.glob(f'{src}/[0-9]*.wav'))
for f in files:
    w = m.generate(f, target_voice_path=ref)
    o = f'{out}/{os.path.basename(f)}'; torchaudio.save(o, w, m.sr); print(o, flush=True)
