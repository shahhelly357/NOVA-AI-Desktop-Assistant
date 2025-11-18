"""Thread-safe TTS wrapper using pyttsx3.

Provides a simple speak(text) function that will not block other threads.
"""
import threading
import queue
import time

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

_engine = None
_speak_lock = threading.Lock()
_queue = queue.Queue()
_worker = None


def _ensure_engine():
    global _engine, _worker
    if _engine is None and pyttsx3 is not None:
        _engine = pyttsx3.init()
        # start worker thread
        _worker = threading.Thread(target=_tts_worker, daemon=True)
        _worker.start()


def _tts_worker():
    global _engine
    while True:
        try:
            text = _queue.get()
            if text is None:
                break
            if _engine:
                try:
                    _engine.say(text)
                    _engine.runAndWait()
                except Exception:
                    # if engine fails, just ignore silently
                    pass
        except Exception:
            time.sleep(0.1)


def speak(text: str):
    """Queue a phrase to be spoken asynchronously."""
    if pyttsx3 is None:
        # fallback: print to console
        print(f"[TTS-disabled] {text}")
        return
    _ensure_engine()
    _queue.put(text)


def stop():
    if pyttsx3 is None:
        return
    _queue.put(None)
