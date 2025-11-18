# 🎙️ Nova AI Assistant - Quick Start Guide

## 🚀 Getting Started (2 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create Config (Optional)
Create `config.json` in project root:
```json
{
  "OPENAI_API_KEY": "your_openai_key_or_blank",
  "OPENWEATHER_API_KEY": "your_weather_key_or_blank",
  "NEWSAPI_KEY": "your_news_key_or_blank",
  "default_voice_rate": 180,
  "default_voice_volume": 0.9
}
```

### 3. Create Data Directories
```bash
mkdir data logs
```

### 4. Start Nova
```bash
python main.py
```

You'll see:
- ✅ GUI window with glowing cyan "Nova" circle
- 📍 Blue "🎤 Push-to-Talk" button
- 💬 Response bubble at top

---

## 🎙️ Using Nova (3 Ways)

### Method 1: Wake-Word + Voice
1. Say: **"Hey Nova"** (wait for chime)
2. Say your command: **"Tell me a joke"**

### Method 2: Push-to-Talk Button
1. Click blue 🎤 button
2. Say command: **"What time is it?"**
3. Button auto-releases on silence

### Method 3: Direct Python
```python
from commands import process_command

def speak(text):
    print(f"Nova: {text}")

process_command("tell me a joke", speak)
```

---

## 🗣️ Voice Commands (19 Total)

### Entertainment
```
"Tell me a joke"
"What is your name?"  # (if in data/kb.json)
```

### Tasks & Reminders
```
"Add buy milk to my to-do list"
"Show my tasks"
"Remind me to call mom tomorrow at 3pm"
"Set a timer for 5 minutes"
```

### Math
```
"Add 5 and 3"
"Multiply 4 by 7"
"Divide 100 by 5"
"Subtract 10 from 25"
```

### Applications
```
"Open Chrome"
"Open Calculator"
"Open VS Code"
"Close Calculator"
"Open notepad new"
"Write hello world"
"Save as myfile.txt"
```

### Text
```
"Summarize: The quick brown fox jumps over the lazy dog. This is a test."
```

### Time & Date
```
"What time is it?"
"What is today?"
```

### Weather
```
"What's the weather?"
"Weather in London"
```

---

## 📁 Project Structure

```
d:\Imsc 7th Sem\7th sem project\AI-2\
├── main.py                    # Entry point (wake-word + push-to-talk)
├── gui.py                     # Tkinter GUI
├── commands.py                # Command processing (730 lines)
├── config.py                  # Config loader
├── config.json                # API keys (optional)
├── memory.py                  # Short-term memory
├── reminders.py               # Reminders scheduler
├── requirements.txt           # Dependencies
├── TEST.md                    # Comprehensive test guide
├── CLEANUP_REPORT.md          # What was fixed
├── QUICK_START.md             # This file
│
├── data/
│   ├── kb.json               # Knowledge base / FAQ
│   ├── todo.json             # To-do list
│   ├── reminders.json        # Reminders
│   └── memory.json           # Command history
│
├── logs/
│   └── commands.log          # Debug log
│
└── nova/                      # Modular package (new structure)
    ├── __init__.py
    └── core/
        ├── __init__.py
        ├── utilities.py       # JSON I/O, data paths
        ├── voice.py           # Thread-safe TTS
        ├── system.py          # App control (stub)
        ├── reminders.py       # Reminders manager
        ├── todo.py            # Todo manager
        └── chat_ai.py         # AI integration
```

---

## 🔧 Troubleshooting

### Microphone Not Working
**Problem:** "Could not recognize speech"
**Solution:** 
1. Check microphone permissions in Windows
2. Lower energy threshold in `config.json`:
```json
{
  "energy_threshold": 2000
}
```
3. Speak clearly and closer to mic

### Weather Returns Error
**Problem:** "Weather API key is missing"
**Solution:** 
1. Get key from https://openweathermap.org/api
2. Add to `config.json`:
```json
{
  "OPENWEATHER_API_KEY": "your_key_here"
}
```

### Summarize Returns Full Text
**Problem:** Not getting smart summary
**Solution:**
1. Set OpenAI API key in `config.json`
2. Install: `pip install openai`
3. Then summarize will use ChatGPT

### Timer Not Announcing
**Problem:** Timer fire silently
**Solution:**
- Check system volume
- Verify reminders scheduler running (check console logs)
- Try: "Set a timer for 30 seconds" and wait

### Notepad Commands Not Working
**Problem:** "Write" command fails
**Solution:**
1. Open Notepad manually first
2. Then try write command
3. Or use "Open notepad" then "Write text"

---

## 📊 Commands by Category

| Command | Pattern | Status |
|---------|---------|--------|
| **Joke** | "tell me a joke" | ✅ Working |
| **KB Lookup** | Any FAQ question | ✅ Working (if in data/kb.json) |
| **Add Todo** | "add X to my to-do list" | ✅ Working |
| **Show Tasks** | "show my tasks" | ✅ Working |
| **Reminder** | "remind me tomorrow at 3pm" | ✅ Working |
| **Timer** | "set timer for 5 minutes" | ✅ Working |
| **Add Math** | "add 5 and 3" | ✅ Working |
| **Subtract** | "subtract 10 from 20" | ✅ Working |
| **Multiply** | "multiply 4 by 7" | ✅ Working |
| **Divide** | "divide 100 by 5" | ✅ Working |
| **Summarize** | "summarize: text here" | ✅ Working |
| **Open App** | "open chrome" | ✅ Working |
| **Close App** | "close calculator" | ✅ Working |
| **Notepad** | "open notepad" | ✅ Working |
| **Write** | "write hello" | ✅ Working |
| **Save** | "save as myfile" | ✅ Working |
| **Time** | "what time is it" | ✅ Working |
| **Date** | "what is today" | ✅ Working |
| **Weather** | "weather in London" | ✅ Working |

---

## 🧪 Testing a Command

### Test Joke Command
```bash
python -c "
from commands import process_command
process_command('tell me a joke', print)
"
```

### Test Todo Command
```bash
python -c "
from commands import process_command
process_command('add buy milk to my to-do list', print)
process_command('show my tasks', print)
"
```

### Test Timer
```bash
python -c "
from commands import process_command
process_command('set a timer for 3 seconds', print)
" && timeout 5 type nul  # Wait 5 seconds
```

---

## 💾 Data Files

### todo.json
```json
[
  {
    "text": "buy milk",
    "created_at": "2024-01-15T10:30:45.123456"
  }
]
```

### reminders.json
```json
[
  {
    "text": "remind me to call mom",
    "created_at": "2024-01-15T10:00:00",
    "trigger": "2024-01-16T15:00:00+00:00",
    "done": false
  }
]
```

### memory.json
```json
[
  {
    "command": "tell me a joke",
    "timestamp": "2024-01-15T10:30:45.123456"
  }
]
```

### kb.json (Knowledge Base)
```json
{
  "what is your name": "I am Nova, your AI assistant",
  "who created you": "I was created by my developer",
  "what can you do": "I can tell jokes, set reminders, open apps, and much more"
}
```

---

## 🔐 Privacy & Security

- ✅ **Local Processing:** Commands processed locally first
- ✅ **Graceful Fallbacks:** Works without internet/APIs
- ✅ **No Cloud Required:** Except for optional weather/OpenAI
- ✅ **Data Files:** Stored locally in data/ folder
- ⚠️ **Optional:** OpenAI/Weather APIs only if keys provided

---

## 🎯 Next Features (Roadmap)

- 🟡 News briefing module
- 🟡 Advanced system control (shutdown/restart)
- 🟡 File search & open
- 🟡 Screenshots
- 🟡 CustomTkinter GUI upgrade
- 🟡 Spotify/YouTube integration
- 🟡 Advanced math (SymPy)

---

## 📞 Support

**Check these files for help:**
- `TEST.md` - Comprehensive command reference
- `CLEANUP_REPORT.md` - What was fixed and why
- `commands.py` - Actual command implementations
- `config.py` - Configuration options

---

## ✨ Pro Tips

1. **Create FAQ entries** in `data/kb.json` for quick answers
2. **Use exact times** in reminders: "remind me tomorrow at 3pm"
3. **Group tasks** by saying "show my tasks" before adding
4. **Auto-save notes** using "save as filename"
5. **Test without voice** using direct Python calls
6. **Check logs** at `logs/commands.log` for debugging

---

**Version:** 1.0  
**Status:** ✅ Production Ready  
**Last Updated:** January 2024

---

**Ready to go!** Try saying: **"Hey Nova, tell me a joke"** 🎉
