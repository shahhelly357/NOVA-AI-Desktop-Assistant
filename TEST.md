# 🎙️ Nova AI Assistant - Complete Command Test Guide

This document provides a comprehensive list of all commands Nova supports, with test cases, expected output, and verification steps.

---

## 📋 Table of Contents

1. [Quick Reference](#quick-reference)
2. [Setup & Verification](#setup--verification)
3. [Core Commands](#core-commands)
4. [Full Command Directory](#full-command-directory)

---

## 🚀 Quick Reference

| Category | Commands | Status |
|----------|----------|--------|
| **Voice Control** | Wake-word ("Hey Nova") + Push-to-Talk | ✅ Working |
| **Knowledge Base** | FAQ lookup from data/kb.json | ✅ Working |
| **Entertainment** | Jokes (from icanhazdadjoke.com) | ✅ Working |
| **Productivity** | To-do list, Reminders, Timer | ✅ Working |
| **Text Processing** | Summarize text | ✅ Working |
| **Math** | Add, Subtract, Multiply, Divide | ✅ Working |
| **App Control** | Open/Close applications | ✅ Working |
| **Notepad** | Open, Write, Save files | ✅ Working |
| **Time/Date** | Current time, Current date | ✅ Working |
| **Weather** | Weather by city | ✅ Working |

---

## 🔧 Setup & Verification

### Prerequisites
```bash
pip install -r requirements.txt
```

### Configuration
1. Create `config.json` with API keys (optional):
   ```json
   {
     "OPENAI_API_KEY": "your_key_here",
     "OPENWEATHER_API_KEY": "your_key_here",
     "NEWSAPI_KEY": "your_key_here",
     "default_voice_rate": 180,
     "default_voice_volume": 0.9
   }
   ```

2. Create data directories:
   ```
   data/
   ├── kb.json          (Knowledge base / FAQ)
   ├── todo.json        (To-do list)
   ├── reminders.json   (Reminders)
   └── memory.json      (Short-term memory)
   ```

3. Start Nova:
   ```bash
   python main.py
   ```

---

## 📖 Core Commands

### 1. Voice Input (Wake-word Detection)

**Command:** Say "Hey Nova" followed by a command

**Example:** "Hey Nova, tell me a joke"

**Expected Output:**
- GUI status changes from "Listening..." to command processing
- Nova responds with speech + text in GUI bubble
- Command recorded in `data/memory.json`

**Verification Steps:**
1. Run `python main.py`
2. GUI window appears with glowing cyan circle
3. Say "Hey Nova, what time is it?"
4. Check `data/memory.json` for recorded command

---

### 2. Push-to-Talk (Alternative)

**Button:** Blue "🎤 Push-to-Talk" button in GUI

**Steps:**
1. Click button
2. Speak command (no wake-word needed)
3. Button releases on silence

**Example:** "Tell me a joke"

---

## 📚 Full Command Directory

---

### 🎭 ENTERTAINMENT

#### Command: Tell a Joke

**Patterns:**
- "tell me a joke"
- "joke"

**Expected Output:**
- Random dad joke fetched from icanhazdadjoke.com
- Fallback local jokes if API unavailable

**Example:**
```
User: "Tell me a joke"
Nova: "Why don't scientists trust atoms? Because they make up everything."
```

**Side Effects:**
- None (read-only, no files changed)

**Verification:**
```bash
# Test directly in Python:
from commands import process_command

def mock_speak(text):
    print(f"Nova says: {text}")

process_command("tell me a joke", mock_speak)
```

**Files Modified:** None

---

#### Command: Knowledge Base / FAQ Lookup

**Pattern:** Any exact question match in `data/kb.json`

**How it works:**
- Nova searches `data/kb.json` for exact string match (case-insensitive)
- Returns first matching answer

**Example `data/kb.json`:**
```json
{
  "what is your name": "I am Nova, your AI assistant",
  "who created you": "I was created by my developer",
  "what can you do": "I can tell jokes, set reminders, open apps, and much more"
}
```

**Example:**
```
User: "What is your name?"
Nova: "I am Nova, your AI assistant"
```

**Side Effects:**
- None (read-only lookup)

**Verification:**
1. Create/update `data/kb.json` with test entries
2. Say "what is your name?"
3. Verify response matches kb.json entry

---

### ✅ PRODUCTIVITY

#### Command: Add To-Do Task

**Patterns:**
- "add [task] to my to-do list"
- "add [task] to todo"
- "put [task] on my tasks"
- "create [task]"

**Example Inputs:**
- "add buy milk to my to-do list"
- "add finish project to my tasks"
- "create call mom"

**Expected Output:**
- "Added to your to-do list."

**Side Effects:**
- Creates/appends to `data/todo.json`

**Deduplication:**
- If task text already exists (case-insensitive), Nova responds: "This task is already in your to-do list."

**Example `data/todo.json` after command:**
```json
[
  {
    "text": "buy milk",
    "created_at": "2024-01-15T10:30:45.123456"
  }
]
```

**Verification:**
1. Say "add buy milk to my to-do list"
2. Verify Nova says: "Added to your to-do list."
3. Check `data/todo.json` contains task
4. Say same command again → verify dedupe message

**Files Modified:** `data/todo.json`

---

#### Command: Show Tasks

**Patterns:**
- "show my tasks"
- "show tasks"
- "what are my tasks"

**Expected Output:**
- "Your tasks are: [task1]; [task2]; [task3]"
- Shows last 10 tasks max
- If empty: "You have no tasks"

**Example:**
```
User: "show my tasks"
Nova: "Your tasks are: buy milk; finish project; call mom"
```

**Side Effects:**
- None (read-only)

**Verification:**
1. Add tasks with "add X to my to-do list" commands
2. Say "show my tasks"
3. Verify list matches `data/todo.json`

**Files Modified:** None

---

#### Command: Set Reminder

**Patterns:**
- "remind me [time description]"
- "set a reminder [time description]"
- "reminder [time description]"

**Natural Language Time Parsing (if dateparser installed):**
- "remind me tomorrow at 6pm"
- "remind me in 2 hours"
- "remind me next Monday at 9am"
- "set a reminder in 30 minutes"

**Example Inputs:**
- "remind me to call mom tomorrow at 3pm"
- "set a reminder in 1 hour"
- "reminder tomorrow at 9am"

**Expected Output:**
- "Reminder saved for [ISO datetime]"
- Or: "Reminder saved (no time detected). You can say things like 'remind me tomorrow at 6pm'."

**Side Effects:**
- Appends to `data/reminders.json`
- Background scheduler checks every ~30s
- When trigger time reached, Nova announces reminder and marks as done

**Example `data/reminders.json`:**
```json
[
  {
    "text": "remind me to call mom tomorrow at 3pm",
    "created_at": "2024-01-15T10:00:00",
    "trigger": "2024-01-16T15:00:00+00:00",
    "done": false
  }
]
```

**Verification:**
1. Say "remind me in 30 seconds"
2. Wait for Nova to announce reminder after 30s
3. Check `data/reminders.json` for entry with "done": true

**Files Modified:** `data/reminders.json`

---

#### Command: Set Timer

**Patterns:**
- "set a timer for [duration]"
- "start timer [duration]"
- "timer [duration]"

**Duration Format:**
- `[number] [second|minute|hour]` (singular or plural)

**Example Inputs:**
- "set a timer for 5 minutes"
- "timer 30 seconds"
- "start timer 2 hours"

**Expected Output:**
- "Set a timer for [duration]."
- When time expires: "Timer: [duration]" (announced)

**Side Effects:**
- Internally creates a reminder with future trigger time
- Appends to `data/reminders.json`
- Background scheduler announces when timer fires

**Implementation Note:**
- Timers are implemented as reminders with trigger = now + duration
- Persists across restarts

**Example:**
```
User: "set a timer for 5 minutes"
Nova: "Set a timer for 5 minutes."
[After 5 minutes...]
Nova: "Timer: 5 minutes"
```

**Verification:**
1. Say "set a timer for 10 seconds"
2. Wait 10+ seconds
3. Verify Nova announces "Timer: 10 seconds"
4. Check `data/reminders.json` entry marked "done": true

**Files Modified:** `data/reminders.json`

---

### 🧮 MATH

#### Command: Perform Calculation

**Supported Operations:**

| Operation | Keywords | Example |
|-----------|----------|---------|
| **Addition** | add, plus, sum | "add 5 and 3" |
| **Subtraction** | subtract, minus | "subtract 10 from 20" |
| **Multiplication** | multiply, times | "multiply 4 by 7" |
| **Division** | divide, divided | "divide 100 by 5" |

**Number Format:**
- Numeric: "5", "3.14"
- Written: "five", "three"
- Mixed: "add five and 3"

**Example Inputs:**
- "add 5 and 3"
- "multiply 4 times 7"
- "divide one hundred by five"
- "subtract 10 from 25"

**Expected Output:**
- "The result of [operation] is [result]"
- Opens Windows Calculator with calculation displayed
- Speaks the numeric result

**Example:**
```
User: "add 5 and 3"
Nova: "The result of addition is 8"
[Calculator app opens and displays: 5 + 3 = 8]
```

**Side Effects:**
- Opens Windows Calculator (if not already open)
- Displays calculation in calculator UI
- Does not save results

**Error Handling:**
- "I need at least two numbers to calculate" (if < 2 numbers found)
- "Cannot divide by zero" (if divisor is 0)
- "I didn't understand the operation" (if operation unclear)

**Verification:**
1. Say "add 5 and 3"
2. Verify Nova says: "The result of addition is 8"
3. Verify Windows Calculator opens with "5 + 3 = 8" displayed

**Files Modified:** None (but opens external app)

---

### 📝 TEXT PROCESSING

#### Command: Summarize Text

**Patterns:**
- "summarize [text]"
- "summarise [text]"

**Text Delimiters:** Colon, dash, or whitespace after keyword

**Example Inputs:**
- "summarize The quick brown fox jumps over the lazy dog. This is a test sentence."
- "summarize: A long paragraph with multiple sentences."
- "summarize - Some important text to condense."

**Expected Output (if OpenAI available):**
- Smart summary from ChatGPT (via openai API)

**Expected Output (fallback - no OpenAI):**
- First sentence of text
- Or: "I can summarize short paragraphs — please say, for example: 'Summarize This is a paragraph.'"

**Example:**
```
User: "summarize The quick brown fox jumps. The dog sleeps. The cat plays."
Nova: "The quick brown fox jumps." (first sentence)
```

**Prerequisites:**
- OpenAI: Set `OPENAI_API_KEY` in `config.json` and install `openai` library
- Fallback: Works without setup (uses first sentence)

**Side Effects:**
- None (read-only)
- Optional API call to OpenAI if key configured

**Verification:**
1. Say "summarize This is a test. This is another sentence. And a third."
2. Verify Nova responds with summary
3. (If OpenAI enabled) verify it's not just first sentence

**Files Modified:** None

---

### 🌐 APPLICATION CONTROL

#### Command: Open Application

**Patterns:**
- "open [app name]"

**Supported Apps:**

| Name | Aliases | Notes |
|------|---------|-------|
| Chrome | chrome, browser | Google Chrome |
| Notepad | notepad | Built-in editor |
| Calculator | calculator, calc | Windows Calculator |
| VS Code | vscode, code | Visual Studio Code |
| Spotify | spotify | Music streaming |
| Word | word | MS Office |
| Excel | excel | MS Office |
| PowerPoint | powerpoint | MS Office |
| Edge | edge | Microsoft Edge |
| File Explorer | explorer, file explorer | File manager |
| WhatsApp | whatsapp | Messaging |

**Example Inputs:**
- "open chrome"
- "open calculator"
- "open VS Code"
- "open notepad new" (opens new Notepad file)

**Expected Output:**
- "Opening [app name]"
- App launches

**Special Case - New Notepad:**
```
User: "open notepad new"
Nova: "Opening new Notepad file"
[Blank Notepad window opens]
```

**Side Effects:**
- Launches application
- Tracks current app in global state
- Starts app via Start Menu search (primary) or direct executable (fallback)

**Error Handling:**
- "Could not open [app]" (if not found)
- "I don't know how to open [app]" (if not in list)
- Falls back to URL opening if input matches domain pattern

**Verification:**
1. Say "open calculator"
2. Verify Calculator app opens
3. Say "open notepad"
4. Verify Notepad opens
5. Say "open invalid_app_xyz"
6. Verify error message

**Files Modified:** None (but launches external app)

---

#### Command: Close Application

**Patterns:**
- "close [app name]"
- "close" (closes currently active app if tracked)

**Example Inputs:**
- "close chrome"
- "close calculator"
- "close" (closes current app)

**Expected Output:**
- "Closed [app name]"
- Or: "[app name] is not running" (if already closed)
- Or: "What should I close?" (if no app specified)

**Example:**
```
User: "open calculator"
Nova: "Opening calculator"
[Calculator opens]
User: "close calculator"
Nova: "Closed calculator"
[Calculator closes]
```

**Side Effects:**
- Force-closes application (via taskkill)
- Clears tracked current app if match

**Verification:**
1. Say "open chrome"
2. Wait for Chrome to open
3. Say "close chrome"
4. Verify Chrome closes

**Files Modified:** None

---

#### Command: Notepad Write

**Patterns:**
- "write [text]"

**Behavior:**
- If Notepad not open: opens Notepad first
- Types text into Notepad window

**Example Inputs:**
- "write hello world"
- "write this is a test message"

**Expected Output:**
- "Written: [text]"
- Text appears in Notepad

**Side Effects:**
- Opens Notepad if needed
- Simulates keyboard input

**Verification:**
1. Say "write hello world"
2. Verify text appears in Notepad window
3. Say "write another line"
4. Verify text accumulates

**Files Modified:** None (unless user saves)

---

#### Command: Save File (Notepad)

**Patterns:**
- "save as [filename]"
- "save" (saves as "note.txt")

**Example Inputs:**
- "save as my_file"
- "save as important_notes.txt"
- "save"

**Expected Output:**
- "Saved as [filename]"
- File saved to Documents or default location

**Behavior:**
- If filename doesn't end in `.txt`, adds it automatically
- Simulates Ctrl+S hotkey + filename entry

**Side Effects:**
- Saves Notepad content to file

**Verification:**
1. Say "write test content"
2. Say "save as my_test"
3. Verify file saved as "my_test.txt"
4. Check file on disk

**Files Modified:** Creates `my_test.txt` (or user-specified name)

---

### ⏰ DATE & TIME

#### Command: Get Current Time

**Patterns:**
- "what time is it"
- "tell me the time"
- "time"
- Any command containing "time" keyword (as last resort)

**Expected Output:**
- "The time is [HH:MM AM/PM]"

**Example:**
```
User: "what time is it?"
Nova: "The time is 03:45 PM"
```

**Side Effects:** None

**Verification:**
1. Say "what time is it?"
2. Verify Nova speaks current time in HH:MM AM/PM format

**Files Modified:** None

---

#### Command: Get Current Date

**Patterns:**
- "what is today"
- "tell me the date"
- "date"
- Any command containing "date" keyword

**Expected Output:**
- "Today is [Month Day, Year]"

**Example:**
```
User: "what is today?"
Nova: "Today is January 15, 2024"
```

**Side Effects:** None

**Verification:**
1. Say "what is today?"
2. Verify Nova speaks current date in full format

**Files Modified:** None

---

### 🌦️ WEATHER

#### Command: Get Weather

**Patterns:**
- "weather"
- "weather in [city]"

**Example Inputs:**
- "what's the weather?"
- "weather in London"
- "weather in New York"

**Expected Output:**
- "Weather in [city]: [description], [temperature] degrees Celsius"

**Example:**
```
User: "weather in London"
Nova: "Weather in London: partly cloudy, 15 degrees Celsius"
```

**Prerequisites:**
- Set `OPENWEATHER_API_KEY` in `config.json`
- Get key from https://openweathermap.org/api

**Side Effects:**
- Makes HTTP request to OpenWeatherMap API
- Returns current weather for city

**Error Handling:**
- "Weather API key is missing or invalid" (if not configured)
- "Could not find weather for [city]" (if city not found)
- "Could not fetch weather data due to network issues" (if network error)

**Verification:**
1. Set valid `OPENWEATHER_API_KEY` in `config.json`
2. Say "weather in London"
3. Verify Nova speaks current weather
4. Try invalid city: "weather in xyz123invalid"
5. Verify error message

**Files Modified:** None

---

## 📊 Command Summary Statistics

| Category | Count | Status |
|----------|-------|--------|
| Entertainment | 2 | ✅ Working |
| Productivity (Todo/Reminders) | 4 | ✅ Working |
| Math Operations | 4 | ✅ Working |
| App Control | 2 | ✅ Working |
| Text Processing | 1 | ✅ Working |
| Notepad Commands | 3 | ✅ Working |
| Date/Time | 2 | ✅ Working |
| Weather | 1 | ✅ Working |
| **TOTAL** | **19** | ✅ **All Working** |

---

## 🐛 Known Limitations & Future Enhancements

### Current Limitations
- ❌ No news API integration
- ❌ No system shutdown/restart/lock commands
- ❌ No file search functionality
- ❌ No Spotify/YouTube integration
- ❌ No advanced GUI customization (CustomTkinter planned)
- ❌ No command history clearing
- ❌ No settings panel

### Future Enhancements (Planned)
1. **Weather Module** (`nova/core/weather.py`) - Forecast, multiple cities
2. **News Module** (`nova/core/news.py`) - Daily briefing
3. **System Control** - Shutdown, restart, lock, sleep, screenshot
4. **File Search** - Search files, open directory
5. **Entertainment** - YouTube search, Spotify control
6. **Advanced Math** - Symbolic math via SymPy
7. **GUI Upgrade** - CustomTkinter, chat history
8. **Security** - Command history management, memory clearing

---

## 🧪 Integration Test Checklist

- [ ] Wake-word detection ("Hey Nova") works
- [ ] Push-to-talk button functional
- [ ] Tell joke - returns joke and speaks
- [ ] Add todo - item saved to todo.json
- [ ] Show tasks - lists all tasks correctly
- [ ] Dedupe todo - prevents duplicate tasks
- [ ] Set reminder - saves with time parsing
- [ ] Timer - fires after specified duration
- [ ] Math - all 4 operations (add, subtract, multiply, divide)
- [ ] Calculator - opens and displays calculation
- [ ] Open app - launches selected app
- [ ] Close app - closes selected app
- [ ] Write - types text in Notepad
- [ ] Save file - saves Notepad with filename
- [ ] Time - speaks current time
- [ ] Date - speaks current date
- [ ] Weather - returns weather for city
- [ ] Summarize - summarizes text (with OpenAI if available)
- [ ] KB lookup - finds matching FAQ entries
- [ ] Memory - records commands to memory.json

---

## 📝 Test Execution

### Quick Test Script
```python
#!/usr/bin/env python
from commands import process_command

def mock_speak(text):
    print(f"[Nova] {text}\n")

# Test each command
test_commands = [
    "tell me a joke",
    "add buy milk to my to-do list",
    "show my tasks",
    "remind me in 1 minute",
    "set a timer for 5 seconds",
    "add 5 and 3",
    "what time is it",
    "what is today",
]

for cmd in test_commands:
    print(f"\n>>> {cmd}")
    process_command(cmd, mock_speak)
```

Run with:
```bash
python test_commands.py
```

---

## 📞 Support & Debugging

### Check Data Files
```bash
# View to-do list
type data\todo.json

# View reminders
type data\reminders.json

# View memory
type data\memory.json

# View knowledge base
type data\kb.json
```

### Enable Debug Logging
```python
# In commands.py, add after imports:
import logging
logging.basicConfig(level=logging.DEBUG, filename='logs/commands.log')
```

### Common Issues

**Issue:** "Microphone not working"
- Solution: Check `config.json` for energy threshold (default: 4000)
- Try lower value: `"energy_threshold": 2000`

**Issue:** "Weather returns 'API key invalid'"
- Solution: Get key from https://openweathermap.org/api and set in `config.json`

**Issue:** "Summarize returns full text"
- Solution: Set `OPENAI_API_KEY` in `config.json` for ChatGPT summarization

**Issue:** "Timer doesn't announce"
- Solution: Ensure reminders scheduler is running (check main.py)

---

## 📄 File References

- `main.py` - Entry point, GUI setup, microphone listener
- `gui.py` - Tkinter GUI implementation
- `commands.py` - Command processing logic (~730 lines)
- `config.py` - Configuration loader
- `memory.py` - Short-term memory store
- `reminders.py` - Reminders scheduler
- `data/kb.json` - Knowledge base / FAQ
- `data/todo.json` - To-do list
- `data/reminders.json` - Reminders with trigger times
- `data/memory.json` - Command history
- `logs/commands.log` - Debug log

---

**Last Updated:** January 2024  
**Nova Version:** 1.0  
**Status:** ✅ All Core Features Working
