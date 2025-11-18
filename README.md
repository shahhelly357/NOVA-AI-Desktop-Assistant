Nova - AI Assistant (scaffold)

This repository is a local AI voice assistant prototype. The scaffolding added in this commit provides:

- `config.json` for API keys and preferences
- `data/` for `memory.json`, `reminders.json`, and a small `kb.json` for local FAQs
- `logs/commands.log` to store command logs
- `requirements.txt` listing common dependencies

Quick start:
1. Create a Python 3.10+ virtual environment.
2. Install dependencies: pip install -r requirements.txt
3. Put API keys in `config.json` or set environment variables.
4. Run `main.py`.

Notes:
- This change is an initial scaffolding step. Next steps will add memory management, reminders scheduling, AI chat backend, and GUI improvements.
