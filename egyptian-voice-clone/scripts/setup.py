"""One-time setup on any machine (Linux, macOS, Windows, Claude Code cloud).
usage: python3 setup.py            (or: bash setup.sh)
Creates a virtual environment with Chatterbox VC, faster-whisper and Resemblyzer, checks ffmpeg,
then checks that Gemini answers. Prints the python to use for the other scripts.
Env: EGY_VENV (venv path, default ~/.cache/egy-voice/venv)."""
import os, sys, shutil, subprocess, json, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import gemini_key, KEY_FILE

V = os.environ.get('EGY_VENV') or os.path.join(os.path.expanduser('~'), '.cache', 'egy-voice', 'venv')
WIN = os.name == 'nt'
PY = os.path.join(V, 'Scripts' if WIN else 'bin', 'python.exe' if WIN else 'python')
PKGS = ['chatterbox-tts', 'setuptools<81', 'faster-whisper', 'resemblyzer', 'numpy', 'soundfile']
CHECK = 'import chatterbox.vc, faster_whisper, resemblyzer, numpy'


def ok_venv():
    return os.path.exists(PY) and subprocess.run([PY, '-c', CHECK], capture_output=True).returncode == 0


def find_python():
    """A Python 3.10-3.12 to build the venv with (Chatterbox's pinned deps are happiest on 3.11)."""
    for name in ('python3.11', 'python3.12', 'python3.10'):
        p = shutil.which(name)
        if p: return [p]
    if WIN and shutil.which('py'):
        for v in ('3.11', '3.12', '3.10'):
            if subprocess.run(['py', f'-{v}', '-c', ''], capture_output=True).returncode == 0:
                return ['py', f'-{v}']
    if (3, 10) <= sys.version_info[:2] <= (3, 12):
        return [sys.executable]
    return None


if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
    sys.exit('ffmpeg is missing. Install it: macOS `brew install ffmpeg`, Ubuntu/WSL `sudo apt install ffmpeg`, '
             'Windows `winget install Gyan.FFmpeg`, then run setup again.')

if not ok_venv():
    os.makedirs(os.path.dirname(V), exist_ok=True)
    uv = shutil.which('uv')
    if uv:  # fastest; uv fetches Python 3.11 itself if needed
        subprocess.run([uv, 'venv', '-q', '-p', '3.11', V], check=True)
        subprocess.run([uv, 'pip', 'install', '-q', '--python', PY] + PKGS, check=True)
    else:
        base = find_python()
        if not base:
            sys.exit('Need Python 3.10, 3.11 or 3.12 (or `uv`: https://docs.astral.sh/uv/). Install one and run setup again.')
        subprocess.run(base + ['-m', 'venv', V], check=True)
        subprocess.run([PY, '-m', 'pip', 'install', '-q', '--upgrade', 'pip'], check=True)
        subprocess.run([PY, '-m', 'pip', 'install', '-q'] + PKGS, check=True)
    if not ok_venv():
        sys.exit('venv was built but the packages do not import; see the pip output above.')
print('venv ok:', PY)

key = gemini_key()
req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=1',
                             headers={'x-goog-api-key': key} if key else {})
try:
    urllib.request.urlopen(req, timeout=30); print('gemini ok')
except Exception as e:
    code = getattr(e, 'code', e)
    print(f'gemini NOT reachable ({code}). Get a free key at https://aistudio.google.com/apikey and either:\n'
          f'  - set GEMINI_API_KEY in your shell, or\n'
          f'  - save it in {KEY_FILE}, or\n'
          f'  - in Claude Code cloud: add a network secret for generativelanguage.googleapis.com, header x-goog-api-key.\n'
          f'Never paste the key into the chat.')
    sys.exit(2)
