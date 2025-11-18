from pathlib import Path
import json
from datetime import datetime

ROOT = Path(__file__).parent
MEMORY_FILE = ROOT / 'data' / 'memory.json'
MAX_MEMORY = 50


def _load():
    try:
        if MEMORY_FILE.exists():
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return []


def _save(mem_list):
    try:
        MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(mem_list, f, indent=2)
        return True
    except Exception:
        return False


def add_memory(text: str):
    """Append a memory item (string). Keeps only the most recent MAX_MEMORY items."""
    try:
        mem = _load()
        entry = {'text': text, 'ts': datetime.utcnow().isoformat()}
        mem.append(entry)
        # keep only recent
        mem = mem[-MAX_MEMORY:]
        _save(mem)
        return True
    except Exception:
        return False


def get_recent(n: int = 10):
    mem = _load()
    return mem[-n:]
