"""Reminders module: persistence and background scheduler."""
import threading
import time
from datetime import datetime, timezone
import uuid

try:
    import dateparser
except Exception:
    dateparser = None

from .utilities import load_json, save_json, get_data_path, now_iso

_scheduler_thread = None
_stop_event = threading.Event()


def _load():
    return load_json('reminders.json', default=[])


def _save(data):
    save_json('reminders.json', data)


def add_reminder(text: str, when_text=None, trigger_iso=None):
    reminders = _load()
    rid = str(uuid.uuid4())
    created = now_iso()
    trigger = None
    if trigger_iso:
        trigger = trigger_iso
    elif when_text and dateparser:
        dt = dateparser.parse(when_text)
        if dt:
            # normalize to UTC ISO
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            trigger = dt.astimezone(timezone.utc).isoformat()

    item = {'id': rid, 'text': text, 'when': when_text, 'trigger': trigger, 'done': False, 'created': created}
    reminders.append(item)
    _save(reminders)
    return item


def list_reminders(show_all=True):
    items = _load()
    if show_all:
        return items
    return [r for r in items if not r.get('done')]


def mark_done(reminder_id: str):
    items = _load()
    for r in items:
        if r.get('id') == reminder_id:
            r['done'] = True
            _save(items)
            return True
    return False


def _check_and_fire(speak_callback):
    items = _load()
    now = datetime.now(timezone.utc)
    changed = False
    for r in items:
        if r.get('done'):
            continue
        trig = r.get('trigger')
        if not trig:
            continue
        try:
            dt = datetime.fromisoformat(trig)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if dt <= now:
                # fire
                text = r.get('text') or 'Reminder'
                try:
                    speak_callback(f"Reminder: {text}")
                except Exception:
                    pass
                r['done'] = True
                changed = True
        except Exception:
            continue
    if changed:
        _save(items)


def start_scheduler(speak_callback, check_interval=15):
    global _scheduler_thread
    if _scheduler_thread and _scheduler_thread.is_alive():
        return _scheduler_thread

    _stop_event.clear()

    def loop():
        while not _stop_event.is_set():
            try:
                _check_and_fire(speak_callback)
            except Exception:
                pass
            time.sleep(check_interval)

    _scheduler_thread = threading.Thread(target=loop, daemon=True)
    _scheduler_thread.start()
    return _scheduler_thread


def stop_scheduler():
    _stop_event.set()
