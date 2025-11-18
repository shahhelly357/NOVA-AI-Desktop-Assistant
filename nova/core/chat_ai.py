"""Lightweight AI/chat wrapper.

If OpenAI is available and configured, this module will call it. Otherwise it
provides small local fallbacks for summarization and simple chat.
"""
try:
    from openai import OpenAI
    openai_client = None
except Exception:
    openai_client = None

from .utilities import now_iso


def summarize(text: str, max_chars: int = 400):
    if openai_client:
        try:
            resp = openai_client.chat.completions.create(
                model='gpt-3.5-turbo',
                messages=[{'role': 'user', 'content': f"Summarize this: {text}"}],
                max_tokens=200
            )
            return resp.choices[0].message.content.strip()
        except Exception:
            pass
    # fallback: naive summarizer
    text = text.strip()
    if len(text) <= max_chars:
        return text
    # try split by sentences
    sents = text.split('.')
    out = ''
    for s in sents:
        if not s.strip():
            continue
        if len(out) + len(s) + 1 > max_chars:
            break
        out += s.strip() + '. '
    return out.strip()


def chat(prompt: str, context=None):
    if openai_client:
        try:
            messages = []
            if context:
                messages.extend(context)
            messages.append({'role': 'user', 'content': prompt})
            resp = openai_client.chat.completions.create(model='gpt-3.5-turbo', messages=messages, max_tokens=400)
            return resp.choices[0].message.content.strip()
        except Exception:
            pass
    # fallback simple echo/responses
    lower = prompt.lower()
    if 'your name' in lower or 'who made you' in lower:
        return "I am Nova, your desktop assistant. I was assembled from modular Python code."
    if 'what can you do' in lower:
        return "I can manage reminders and todos, open apps, take screenshots, answer quick questions, and speak aloud." 
    return "Sorry, I'm offline for advanced chat. Try a system command or ask for help."
