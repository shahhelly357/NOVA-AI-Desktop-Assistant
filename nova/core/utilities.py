"""Utility helpers: JSON I/O, data paths, simple logging.

Designed to be small, safe, and thread-friendly.
"""
import os
import json
import threading
from datetime import datetime

_io_lock = threading.RLock()


def _pkg_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def data_dir():
    d = os.path.join(_pkg_root(), 'data')
    os.makedirs(d, exist_ok=True)
    return d


def get_data_path(filename: str) -> str:
    return os.path.join(data_dir(), filename)


def load_json(filename: str, default=None):
    path = get_data_path(filename)
    with _io_lock:
        if not os.path.exists(path):
            return default if default is not None else []
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return default if default is not None else []


def save_json(filename: str, data):
    path = get_data_path(filename)
    with _io_lock:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def append_json(filename: str, item):
    arr = load_json(filename, default=[])
    arr.append(item)
    save_json(filename, arr)
    return arr


def log_command(command: str, result: str):
    """Append a command log into logs.txt under data."""
    logs_dir = os.path.join(data_dir(), 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    path = os.path.join(logs_dir, 'logs.txt')
    ts = datetime.utcnow().isoformat() + 'Z'
    line = f"{ts} | {command} -> {result}\n"
    with _io_lock:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(line)


def now_iso():
    return datetime.utcnow().isoformat() + 'Z'
