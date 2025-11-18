"""Configuration loader for Nova assistant.

This module loads settings from `config.json` if present and exposes
commonly used constants for backward compatibility.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).parent
CONFIG_PATH = ROOT / 'config.json'

# Default configuration values
_DEFAULTS = {
	"openai_api_key": "",
	"openweather_api_key": "",
	"newsapi_key": "",
	"default_voice_rate": 180,
	"default_voice_volume": 0.9,
	"wake_word_enabled": True,
	"wake_word": "hey nova",
	"memory_size": 10,
	"theme": "dark",
	"user_profile": {"name": "User", "greeting": "Good morning"}
}


def _load_config():
	if CONFIG_PATH.exists():
		try:
			with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
				cfg = json.load(f)
			# merge defaults
			merged = _DEFAULTS.copy()
			merged.update(cfg)
			return merged
		except Exception:
			# fallback to defaults on error
			return _DEFAULTS.copy()
	else:
		# create a default config file for the user to edit
		try:
			with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
				json.dump(_DEFAULTS, f, indent=2)
		except Exception:
			pass
		return _DEFAULTS.copy()


_CONFIG = _load_config()

# Backwards compatible constants
OPENAI_API_KEY = _CONFIG.get('openai_api_key', '')
OPENWEATHER_API_KEY = _CONFIG.get('openweather_api_key', '')
NEWSAPI_KEY = _CONFIG.get('newsapi_key', '')


def get_config():
	"""Return the loaded configuration dictionary (a copy)."""
	return _CONFIG.copy()


def save_config(updates: dict):
	"""Update and persist configuration with values from `updates` dict."""
	global _CONFIG
	_CONFIG.update(updates)
	try:
		with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
			json.dump(_CONFIG, f, indent=2)
		return True
	except Exception:
		return False


if __name__ == '__main__':
	print('Loaded config from', CONFIG_PATH)
	print(json.dumps(_CONFIG, indent=2))