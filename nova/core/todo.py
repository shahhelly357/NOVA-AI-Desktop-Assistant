"""Simple todo manager backed by JSON file.

Functions: add_task, list_tasks, mark_done, clear_completed
"""
from .utilities import load_json, save_json, now_iso
import uuid


def _load():
    return load_json('todo.json', default=[])


def _save(data):
    save_json('todo.json', data)


def add_task(text: str):
    items = _load()
    # prevent duplicates (case-insensitive exact match)
    for it in items:
        if it.get('text', '').strip().lower() == text.strip().lower():
            return None
    task = {'id': str(uuid.uuid4()), 'text': text.strip(), 'done': False, 'created': now_iso()}
    items.append(task)
    _save(items)
    return task


def list_tasks(all_tasks=False):
    items = _load()
    if all_tasks:
        return items
    return [t for t in items if not t.get('done')]


def mark_done(task_id=None, by_text=None):
    items = _load()
    changed = False
    for t in items:
        if task_id and t.get('id') == task_id:
            t['done'] = True
            changed = True
        elif by_text and t.get('text', '').strip().lower() == by_text.strip().lower():
            t['done'] = True
            changed = True
    if changed:
        _save(items)
    return changed


def clear_completed():
    items = _load()
    remaining = [t for t in items if not t.get('done')]
    _save(remaining)
    return len(items) - len(remaining)
