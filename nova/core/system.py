"""System control helpers: open/close apps, screenshots, stats, power ops.

Keep functions safe and offline-capable.
"""
import os
import subprocess
import shlex
import time
from datetime import datetime

try:
    import psutil
except Exception:
    psutil = None

try:
    import pyautogui
except Exception:
    pyautogui = None

from .utilities import get_data_path


APP_MAP = {
    'notepad': 'notepad.exe',
    'calculator': 'calc.exe',
    'calc': 'calc.exe',
    'chrome': 'chrome.exe',
    'edge': 'msedge.exe',
    'explorer': 'explorer.exe',
    'file explorer': 'explorer.exe',
}


def open_app(name: str):
    exe = APP_MAP.get(name.lower())
    try:
        if exe:
            subprocess.Popen(exe, shell=True)
            return True, f"Opened {name}"
        # fallback: try to launch as path or url
        if os.path.exists(name):
            subprocess.Popen(shlex.quote(name))
            return True, f"Opened {name}"
        return False, f"I don't know how to open {name}"
    except Exception as e:
        return False, f"Error opening {name}: {e}"


def close_app(name: str):
    try:
        # try psutil to kill process by name
        if psutil:
            for p in psutil.process_iter(['name']):
                if p.info.get('name') and name.lower() in p.info['name'].lower():
                    p.kill()
                    return True, f"Closed {name}"
        # fallback: taskkill on Windows
        subprocess.Popen(f'taskkill /IM {name} /F', shell=True)
        return True, f"Attempted to close {name}"
    except Exception as e:
        return False, f"Error closing {name}: {e}"


def take_screenshot(prefix='screenshot'):
    try:
        if pyautogui is None:
            return False, "Screenshot not available (pyautogui missing)"
        out_dir = os.path.join(os.path.dirname(get_data_path('')), '..', 'screenshots')
        out_dir = os.path.abspath(out_dir)
        os.makedirs(out_dir, exist_ok=True)
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        path = os.path.join(out_dir, f"{prefix}_{ts}.png")
        img = pyautogui.screenshot()
        img.save(path)
        return True, path
    except Exception as e:
        return False, f"Screenshot failed: {e}"


def get_stats():
    if psutil is None:
        return {
            'cpu_percent': None,
            'ram_percent': None,
            'battery': None
        }
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory().percent
    batt = None
    try:
        sb = psutil.sensors_battery()
        if sb:
            batt = {'percent': sb.percent, 'plugged': sb.power_plugged}
    except Exception:
        batt = None
    return {'cpu_percent': cpu, 'ram_percent': mem, 'battery': batt}


def shutdown():
    try:
        if os.name == 'nt':
            subprocess.Popen('shutdown /s /t 5', shell=True)
        else:
            subprocess.Popen('shutdown -h now', shell=True)
        return True, 'Shutting down'
    except Exception as e:
        return False, str(e)


def restart():
    try:
        if os.name == 'nt':
            subprocess.Popen('shutdown /r /t 5', shell=True)
        else:
            subprocess.Popen('reboot', shell=True)
        return True, 'Restarting'
    except Exception as e:
        return False, str(e)


def lock():
    try:
        if os.name == 'nt':
            subprocess.Popen('rundll32.exe user32.dll,LockWorkStation', shell=True)
            return True, 'Locked'
        return False, 'Lock not supported on this platform'
    except Exception as e:
        return False, str(e)


def search_files(name: str, start_path=None, max_results=20):
    start = start_path or os.path.expanduser('~')
    matches = []
    name_lower = name.lower()
    for root, dirs, files in os.walk(start):
        for f in files:
            if name_lower in f.lower():
                matches.append(os.path.join(root, f))
                if len(matches) >= max_results:
                    return matches
    return matches
