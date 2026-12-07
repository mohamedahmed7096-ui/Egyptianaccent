"""Shared helpers: where the Gemini key comes from and which device to run models on."""
import os

KEY_FILE = os.path.join(os.path.expanduser('~'), '.config', 'egy-voice', 'gemini_key')


def gemini_key():
    """GEMINI_API_KEY or GOOGLE_API_KEY, else ~/.config/egy-voice/gemini_key, else None
    (None is fine where a proxy adds the x-goog-api-key header, as Claude Code cloud does)."""
    for name in ('GEMINI_API_KEY', 'GOOGLE_API_KEY'):
        if os.environ.get(name, '').strip():
            return os.environ[name].strip()
    if os.path.exists(KEY_FILE):
        k = open(KEY_FILE).read().strip()
        return k or None
    return None


def device():
    """EGY_DEVICE if set (cpu, cuda, mps), else cuda when an NVIDIA GPU is usable, else cpu."""
    d = os.environ.get('EGY_DEVICE', '').strip()
    if d:
        return d
    try:
        import torch
        return 'cuda' if torch.cuda.is_available() else 'cpu'
    except Exception:
        return 'cpu'
