import subprocess
import datetime
import requests
import json
import re
import pyautogui
import time
import os
import threading
from config import OPENWEATHER_API_KEY, OPENAI_API_KEY
try:
    import memory
except Exception:
    memory = None


# optional natural language date parser
try:
    import dateparser
except Exception:
    dateparser = None

# optional OpenAI client
try:
    from openai import OpenAI
    openai_client = None
    if OPENAI_API_KEY:
        try:
            openai_client = OpenAI(api_key=OPENAI_API_KEY)
        except Exception:
            pass
except Exception:
    openai_client = None

import os
import re
import time
import json
import shutil
import datetime
import requests
import urllib.parse
import subprocess
import pyautogui
from config import OPENWEATHER_API_KEY

current_app = None  # Global to track current active app

# ---------------------------------------------
# 🧮 Utility Functions
# ---------------------------------------------
def extract_numbers(text):
    """Extract all numbers from text, including written numbers"""
    number_words = {
        'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4,
        'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
        'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13,
        'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
        'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30,
        'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70,
        'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000
    }
    
    words = text.lower().split()
    numbers = []

    for match in re.findall(r'\d+\.?\d*', text):
        numbers.append(float(match))

    for word in words:
        if word in number_words:
            numbers.append(float(number_words[word]))

    return numbers

def perform_calculation(command):
    """Parse and perform calculation"""
    numbers = extract_numbers(command)

    if len(numbers) < 2:
        return (None, "I need at least two numbers to calculate", None, None)

    cmd_lower = command.lower()
    if any(word in cmd_lower for word in ['add', 'plus', 'sum']):
        result = sum(numbers)
        operation = "addition"
        op_symbol = '+'
    elif any(word in cmd_lower for word in ['subtract', 'minus']):
        result = numbers[0] - numbers[1]
        operation = "subtraction"
        op_symbol = '-'
    elif any(word in cmd_lower for word in ['multiply', 'times']):
        result = numbers[0] * numbers[1]
        operation = "multiplication"
        op_symbol = '*'
    elif any(word in cmd_lower for word in ['divide', 'divided']):
        if numbers[1] == 0:
            return (None, "Cannot divide by zero", None, None)
        result = numbers[0] / numbers[1]
        operation = "division"
        op_symbol = '/'
    else:
        return (None, "I didn't understand the operation", None, None)

    return (result, operation, op_symbol, numbers)

def show_in_calculator(numbers, op_symbol, result, speak_callback):
    """Display calculation in Windows Calculator and speak the answer"""
    global current_app
    try:
        if current_app != "calculator":
            pyautogui.hotkey('win')
            time.sleep(0.5)
            pyautogui.write('Calculator', interval=0.05)
            time.sleep(0.5)
            pyautogui.press('enter')
            current_app = "calculator"
            speak_callback("Opening calculator")
            time.sleep(2.5)
        
        pyautogui.press('esc')
        time.sleep(0.2)
        
        num1 = str(int(numbers[0])) if numbers[0].is_integer() else str(numbers[0])
        num2 = str(int(numbers[1])) if numbers[1].is_integer() else str(numbers[1])

        pyautogui.write(num1, interval=0.1)
        pyautogui.press(op_symbol)
        pyautogui.write(num2, interval=0.1)
        pyautogui.press('enter')

        result_int = int(result) if isinstance(result, float) and result.is_integer() else result
        speak_callback(f"The answer is {result_int}")
        return True
    except Exception as e:
        print(f"❌ Calculator display error: {e}")
        return False

# ---------------------------------------------
# 🌐 Universal App Finder (Fallback)
# ---------------------------------------------
def find_app(executable_names):
    """Try to find app in PATH or common install locations (used as fallback)"""
    for exe in executable_names:
        path = shutil.which(exe)
        if path:
            return path
        common_paths = [
            os.path.join(os.environ.get("ProgramFiles", ""), exe),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), exe),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), exe),
            os.path.join(os.environ.get("APPDATA", ""), exe),
            os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft Office\\root\\Office16", exe),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft Office\\root\\Office16", exe),
            os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft Office\\root\\Office15", exe),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft Office\\root\\Office15", exe),
            os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft Office\\root\\Office14", exe),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft Office\\root\\Office14", exe),
        ]
        for p in common_paths:
            if os.path.exists(p):
                return p
    return None

# ---------------------------------------------
# 🧠 Main Command Processor
# ---------------------------------------------
def process_command(command, speak_callback):
    global current_app
    cmd_lower = command.lower()
    tokens = cmd_lower.split()

    response = "Sorry, I didn't understand that command."

    # record to short-term memory (best-effort)
    try:
        if memory:
            memory.add_memory(command)
    except Exception:
        pass

    # -------------------------------
    # LOCAL KNOWLEDGE / FAQ
    # -------------------------------
    try:
        kb_path = os.path.join(os.path.dirname(__file__), 'data', 'kb.json')
        if os.path.exists(kb_path):
            with open(kb_path, 'r', encoding='utf-8') as f:
                kb = json.load(f)
            # simple exact-match FAQ
            for q, ans in kb.items():
                if q in cmd_lower:
                    speak_callback(ans)
                    return ans
    except Exception:
        pass

    # -------------------------------
    # JOKES
    # -------------------------------
    if 'joke' in cmd_lower or 'tell me a joke' in cmd_lower:
        try:
            headers = {'Accept': 'application/json', 'User-Agent': 'Nova/1.0'}
            r = requests.get('https://icanhazdadjoke.com/', headers=headers, timeout=5)
            if r.status_code == 200:
                joke = r.json().get('joke')
                speak_callback(joke)
                return joke
        except Exception:
            # fallback list
            jokes = [
                "Why don't scientists trust atoms? Because they make up everything.",
                "I told my computer I needed a break, and it said 'No problem — I'll go to sleep.'"
            ]
            joke = jokes[0]
            speak_callback(joke)
            return joke

    # -------------------------------
    # SUMMARIZE (improved fallback)
    # -------------------------------
    if re.search(r"\b(summarize|summarise)\b", cmd_lower):
        # capture text after the word 'summarize' (colon, dash, or whitespace)
        m = re.search(r'\b(?:summarize|summarise)\b[:\-\s]*(.*)', command, flags=re.I | re.S)
        summary = None
        if m:
            text = m.group(1).strip(' "\'')
            if text:
                # naive summary: prefer first sentence
                sentences = re.split(r'(?<=[.!?])\s+', text)
                if sentences and len(sentences[0].strip()) > 0:
                    summary = sentences[0].strip()
                else:
                    words = text.split()
        # Prefer OpenAI (if available and key present) for better summaries
        if openai_client and OPENAI_API_KEY and text:
            try:
                # Use chat completion for summarization
                prompt = f"Please provide a concise summary of the following text:\n\n{text}"
                resp = openai_client.chat.completions.create(
                    model='gpt-3.5-turbo',
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=150,
                    temperature=0.2,
                )
                content = resp.choices[0].message.content
                summary = content.strip() if content else None
            except Exception:
                summary = None
                summary = None

        if not summary:
            if not summary:
                summary = "I can summarize short paragraphs — please say, for example: 'Summarize This is a paragraph.'"
            # If we have extracted text but OpenAI not available, prefer first sentence
            if text and summary.startswith('I can summarize'):
                sentences = re.split(r'(?<=[.!?])\s+', text)
                if sentences and len(sentences[0].strip()) > 0:
                    summary = sentences[0].strip()

        speak_callback(summary)
        return summary

    # -------------------------------
    # REMINDERS (with natural-language time parsing if available)
    # -------------------------------
    if re.search(r'\b(remind me|set a reminder|reminder)\b', cmd_lower):
        try:
            reminder_text = command
            parsed_dt = None
            trigger_iso = None
            if dateparser:
                try:
                    parsed_dt = dateparser.parse(command, settings={'PREFER_DATES_FROM': 'future'})
                except Exception:
                    parsed_dt = None

            if parsed_dt:
                # ensure timezone aware (assume local if naive)
                local_tz = datetime.datetime.now().astimezone().tzinfo
                if parsed_dt.tzinfo is None:
                    parsed_dt = parsed_dt.replace(tzinfo=local_tz)
                trigger_iso = parsed_dt.astimezone(datetime.timezone.utc).isoformat()

           
            else:
                reminders_file = os.path.join(os.path.dirname(__file__), 'data', 'reminders.json')
                reminders = []
                if os.path.exists(reminders_file):
                    with open(reminders_file, 'r', encoding='utf-8') as f:
                        reminders = json.load(f)
                reminder = {
                    'text': reminder_text,
                    'created_at': datetime.datetime.now().isoformat(),
                    'trigger': trigger_iso,
                    'done': False
                }
                reminders.append(reminder)
                with open(reminders_file, 'w', encoding='utf-8') as f:
                    json.dump(reminders, f, indent=2)

            if trigger_iso and parsed_dt:
                resp = f'Reminder saved for {parsed_dt.isoformat()}'
            else:
                resp = 'Reminder saved (no time detected). You can say things like "remind me tomorrow at 6pm".'
            speak_callback(resp)
            return resp
        except Exception as e:
            print('Reminder error:', e)
            speak_callback('Could not save reminder')
            return 'Could not save reminder'

    # -------------------------------
    # TODO / TASKS (more flexible parsing)
    # -------------------------------
    try:
        todo_file = os.path.join(os.path.dirname(__file__), 'data', 'todo.json')
        todos = []
        if os.path.exists(todo_file):
            with open(todo_file, 'r', encoding='utf-8') as f:
                todos = json.load(f)

        # Try several patterns to extract the task text
        m = re.search(r'(?:add|put|create)\s+(?:to\s+my\s+)?(?:to-?do|todo|task|tasks)\s+(?:list\s+)?(.+)', command, flags=re.I)
        if not m:
            m = re.search(r'(?:add|put|create)\s+(.+)\s+(?:to\s+my\s+)?(?:todo|to-?do|tasks?)', command, flags=re.I)
        if not m:
            # fallback: 'add buy milk'
            m = re.search(r'^(?:add|put|create)\s+(.+)', command, flags=re.I)

        if m:
            todo_text = m.group(1).strip(' "\'')
            if todo_text:
                # dedupe exact text entries (case-insensitive)
                existing_texts = [t.get('text','').strip().lower() for t in todos]
                if todo_text.strip().lower() in existing_texts:
                    resp = 'This task is already in your to-do list.'
                    speak_callback(resp)
                    return resp
                todos.append({'text': todo_text, 'created_at': datetime.datetime.now().isoformat()})
                with open(todo_file, 'w', encoding='utf-8') as f:
                    json.dump(todos, f, indent=2)
                resp = 'Added to your to-do list.'
                speak_callback(resp)
                return resp
    except Exception as e:
        print('Todo error:', e)
        speak_callback('Could not add to to-do')
        return 'Could not add to to-do'

    if 'show my tasks' in cmd_lower or 'show tasks' in cmd_lower or 'what are my tasks' in cmd_lower:
        try:
            todo_file = os.path.join(os.path.dirname(__file__), 'data', 'todo.json')
            todos = []
            if os.path.exists(todo_file):
                with open(todo_file, 'r', encoding='utf-8') as f:
                    todos = json.load(f)
            if not todos:
                speak_callback('You have no tasks')
                return 'You have no tasks.'
            msg = 'Your tasks are: ' + '; '.join([t.get('text', '') for t in todos[-10:]])
            speak_callback(msg)
            return msg
        except Exception as e:
            print('Show tasks error:', e)
            speak_callback('Could not read tasks')
            return 'Could not read tasks'

    # -------------------------------
    # -------------------------------
    # TIMER (implemented via reminders scheduler)
    # -------------------------------
    # Timers are implemented by creating a reminder with a trigger time
    # a specified duration from now. This uses the reminders scheduler so
    # timers persist and are announced safely.
    m_timer = re.search(r'(?:(?:set|start)\s+(?:a\s+)?timer\s+for|timer\s+for)\s*(\d+)\s*(seconds|second|minutes|minute|hours|hour)\b', cmd_lower)
    if not m_timer:
        # also match 'set timer 10 minutes' or 'timer 10 seconds'
        m_timer = re.search(r'\b(?:timer|set\s+timer)\b\s*(\d+)\s*(seconds|second|minutes|minute|hours|hour)\b', cmd_lower)
    if m_timer:
        try:
            val = int(m_timer.group(1))
            unit = m_timer.group(2)
            seconds = val
            if 'minute' in unit:
                seconds = val * 60
            if 'hour' in unit:
                seconds = val * 3600

            # compute trigger as UTC ISO
            try:
                from datetime import timezone
                trigger_dt = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=seconds)
                trigger_iso = trigger_dt.isoformat()
            except Exception:
                trigger_iso = None
                reminders_file = os.path.join(os.path.dirname(__file__), 'data', 'reminders.json')
                reminders = []
                if os.path.exists(reminders_file):
                    with open(reminders_file, 'r', encoding='utf-8') as f:
                        reminders = json.load(f)
                with open(reminders_file, 'w', encoding='utf-8') as f:
                    json.dump(reminders, f, indent=2)

            resp = f'Set a timer for {val} {unit}.'
            speak_callback(resp)
            return resp
        except Exception as e:
            print('Timer error:', e)
            speak_callback('Could not set timer')
            return 'Could not set timer'

    # -------------------------------
    # OPEN APPLICATION (Start Menu)
    # -------------------------------
    if "open" in tokens:
        app_index = tokens.index("open") + 1
        if app_index < len(tokens):
            app_name = ' '.join(tokens[app_index:]).strip().lower()

            # Map app names for Start Menu search
            app_aliases = {
                'chrome': 'Google Chrome',
                'browser': 'Google Chrome',
                'whatsapp': 'WhatsApp',
                'notepad': 'Notepad',
                'calculator': 'Calculator',
                'calc': 'Calculator',
                'vscode': 'Visual Studio Code',
                'code': 'Visual Studio Code',
                'spotify': 'Spotify',
                'word': 'Word',
                'excel': 'Excel',
                'powerpoint': 'PowerPoint',
                'edge': 'Microsoft Edge',
                'explorer': 'File Explorer',
                'file explorer': 'File Explorer'
            }

            # Fallback executable names for direct launch if Start Menu fails
            app_exe_fallback = {
                'chrome': ['chrome.exe', 'Google\\Chrome\\Application\\chrome.exe'],
                'whatsapp': ['WhatsApp.exe', 'WhatsApp\\WhatsApp.exe'],
                'notepad': ['notepad.exe'],
                'calculator': ['calc.exe', 'CalculatorApp.exe'],
                'vscode': ['Code.exe', 'Microsoft VS Code\\Code.exe'],
                'code': ['Code.exe', 'Microsoft VS Code\\Code.exe'],
                'spotify': ['Spotify.exe', 'Spotify\\Spotify.exe'],
                'word': ['WINWORD.EXE', 'Microsoft Office\\root\\Office16\\WINWORD.EXE', 'Microsoft Office\\root\\Office15\\WINWORD.EXE', 'Microsoft Office\\root\\Office14\\WINWORD.EXE'],
                'excel': ['EXCEL.EXE', 'Microsoft Office\\root\\Office16\\EXCEL.EXE', 'Microsoft Office\\root\\Office15\\EXCEL.EXE', 'Microsoft Office\\root\\Office14\\EXCEL.EXE'],
                'powerpoint': ['POWERPNT.EXE', 'Microsoft Office\\root\\Office16\\POWERPNT.EXE', 'Microsoft Office\\root\\Office15\\POWERPNT.EXE', 'Microsoft Office\\root\\Office14\\POWERPNT.EXE'],
                'edge': ['msedge.exe'],
                'explorer': ['explorer.exe'],
                'file explorer': ['explorer.exe']
            }

            # Handle "open new file in notepad" or similar
            if "notepad" in app_name and "new" in tokens:
                try:
                    subprocess.Popen('notepad.exe')
                    speak_callback("Opening new Notepad file")
                    time.sleep(1.5)
                    current_app = "notepad"
                    response = "New Notepad file opened"
                    return response
                except Exception as e:
                    print(f"❌ Notepad open error: {e}")
                    response = "Could not open new Notepad file"
                    speak_callback(response)
                    return response

            search_name = app_aliases.get(app_name, app_name)
            try:
                # Use Start Menu search to open the app
                pyautogui.hotkey('win')
                time.sleep(0.5)
                pyautogui.write(search_name, interval=0.05)
                time.sleep(0.5)
                pyautogui.press('enter')
                speak_callback(f"Opening {app_name}")
                current_app = app_name
                time.sleep(1.5)
                response = f"Opened {app_name}"
            except Exception as e:
                print(f"❌ Start Menu open error: {e}")
                # Fallback to direct executable launch
                exe_names = app_exe_fallback.get(app_name)
                if exe_names:
                    exe_path = find_app(exe_names)
                    if exe_path:
                        try:
                            subprocess.Popen(exe_path, shell=True)
                            speak_callback(f"Opening {app_name} (via fallback)")
                            current_app = app_name
                            response = f"Opened {app_name} (via fallback)"
                        except Exception as e:
                            print(f"❌ Fallback open error: {e}")
                            response = f"Could not open {app_name}"
                            speak_callback(response)
                    else:
                        # Only attempt URL if input matches a valid URL pattern
                        if re.match(r'^(https?://)?[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', app_name):
                            url = f"https://{app_name}" if not app_name.startswith(('http://', 'https://')) else app_name
                            try:
                                subprocess.Popen(f'start {url}', shell=True)
                                speak_callback(f"Opening {url}")
                                response = f"Opened {url}"
                            except Exception as e:
                                print(f"❌ URL open error: {e}")
                                response = f"Could not open {app_name} or {url}"
                                speak_callback(response)
                        else:
                            response = f"Could not find {app_name}"
                            speak_callback(response)
                else:
                    response = f"I don’t know how to open {app_name}"
                    speak_callback(response)
            return response

    # -------------------------------
    # MATH OPERATIONS
    # -------------------------------
    math_keywords = ['add', 'subtract', 'multiply', 'divide', 'plus', 'minus', 'times', 'divided']
    if any(keyword in cmd_lower for keyword in math_keywords):
        result, operation, op_symbol, numbers = perform_calculation(command)
        if result is not None:
            response = f"The result of {operation} is {int(result) if isinstance(result, float) and result.is_integer() else result}"
            speak_callback(response)
            if show_in_calculator(numbers, op_symbol, result, speak_callback):
                response += " - Displayed in calculator"
        else:
            response = operation
            speak_callback(response)
        return response

    # -------------------------------
    # NOTEPAD COMMANDS
    # -------------------------------
    if "open" in tokens and "notepad" in tokens and "new" not in tokens:
        try:
            pyautogui.hotkey('win')
            time.sleep(0.5)
            pyautogui.write('Notepad', interval=0.05)
            time.sleep(0.5)
            pyautogui.press('enter')
            speak_callback("Opening notepad")
            time.sleep(1.5)
            current_app = "notepad"
            response = "Notepad opened"
        except:
            response = "Could not open Notepad"
            speak_callback(response)
        return response

    if "write" in tokens:
        if current_app != "notepad":
            try:
                pyautogui.hotkey('win')
                time.sleep(0.5)
                pyautogui.write('Notepad', interval=0.05)
                time.sleep(0.5)
                pyautogui.press('enter')
                speak_callback("Opening notepad")
                time.sleep(1.5)
                current_app = "notepad"
            except:
                response = "Could not open Notepad"
                speak_callback(response)
                return response

        write_index = tokens.index("write") + 1
        text_to_write = ' '.join(tokens[write_index:]).strip()
        if text_to_write:
            try:
                pyautogui.write(text_to_write, interval=0.05)
                response = f"Written: {text_to_write}"
                speak_callback(response)
            except:
                response = "Error writing to notepad"
                speak_callback(response)
        else:
            response = "What should I write?"
            speak_callback(response)
        return response

    if "save" in tokens:
        if current_app == "notepad":
            filename = "note.txt"
            if "as" in tokens:
                as_index = tokens.index("as") + 1
                if as_index < len(tokens):
                    filename = ' '.join(tokens[as_index:]).strip()
            if not filename.endswith('.txt'):
                filename += '.txt'

            try:
                pyautogui.hotkey('ctrl', 's')
                time.sleep(0.8)
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.write(filename)
                pyautogui.press('enter')
                response = f"Saved as {filename}"
                speak_callback(response)
            except:
                response = "Error saving file"
                speak_callback(response)
        else:
            response = "No notepad is open"
            speak_callback(response)
        return response

    # -------------------------------
    # CLOSE APPLICATION
    # -------------------------------
    if "close" in tokens:
        app_to_close = None
        if len(tokens) > 1:
            app_to_close = tokens[-1]
        elif current_app:
            app_to_close = current_app

        if app_to_close:
            exe_map = {
                'chrome': 'chrome.exe', 'browser': 'chrome.exe', 'notepad': 'notepad.exe',
                'calculator': 'CalculatorApp.exe', 'calc': 'calc.exe', 'edge': 'msedge.exe',
                'explorer': 'explorer.exe', 'file explorer': 'explorer.exe',
                'spotify': 'Spotify.exe', 'word': 'WINWORD.EXE', 'excel': 'EXCEL.EXE',
                'powerpoint': 'POWERPNT.EXE'
            }
            exe = exe_map.get(app_to_close, f'{app_to_close}.exe')
            try:
                result = subprocess.call(f'taskkill /IM {exe} /F', shell=True,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if result == 0:
                    response = f"Closed {app_to_close}"
                    speak_callback(response)
                    if current_app == app_to_close:
                        current_app = None
                else:
                    response = f"{app_to_close} is not running"
                    speak_callback(response)
            except Exception as e:
                response = f"Could not close {app_to_close}"
                speak_callback(response)
                print(f"❌ Close error: {e}")
        else:
            response = "What should I close?"
            speak_callback(response)
        return response

    # -------------------------------
    # DATE AND TIME
    # -------------------------------
    if "time" in tokens:
        now = datetime.datetime.now()
        response = f"The time is {now.strftime('%I:%M %p')}"
        speak_callback(response)
        return response

    if "date" in tokens:
        now = datetime.datetime.now()
        response = f"Today is {now.strftime('%B %d, %Y')}"
        speak_callback(response)
        return response

    # -------------------------------
    # WEATHER
    # -------------------------------
    if "weather" in tokens:
        if not OPENWEATHER_API_KEY or OPENWEATHER_API_KEY == 'your_openweathermap_api_key_here':
            response = "Weather API key is missing or invalid. Please set a valid key in config.py."
            speak_callback(response)
            return response

        city = "London"
        if "in" in tokens:
            in_index = tokens.index("in") + 1
            if in_index < len(tokens):
                city = ' '.join(tokens[in_index:]).strip()

        city_encoded = urllib.parse.quote(city)
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city_encoded}&appid={OPENWEATHER_API_KEY}&units=metric"
        try:
            res = requests.get(url, timeout=3)
            res.raise_for_status()
            data = res.json()
            if data.get('cod') == 200:
                temp = data['main']['temp']
                desc = data['weather'][0]['description']
                response = f"Weather in {city}: {desc}, {temp} degrees Celsius"
            else:
                response = f"Could not find weather for {city}: {data.get('message', 'Unknown error')}"
                print(f"❌ Weather API error: {data}")
        except requests.exceptions.RequestException as e:
            print(f"❌ Weather request error: {e}")
            try:
                time.sleep(1)
                res = requests.get(url, timeout=3)
                res.raise_for_status()
                data = res.json()
                if data.get('cod') == 200:
                    temp = data['main']['temp']
                    desc = data['weather'][0]['description']
                    response = f"Weather in {city}: {desc}, {temp} degrees Celsius"
                else:
                    response = f"Could not find weather for {city}: {data.get('message', 'Unknown error')}"
                    print(f"❌ Weather API error (retry): {data}")
            except requests.exceptions.RequestException as e:
                response = "Could not fetch weather data due to network issues"
                print(f"❌ Weather request error (retry): {e}")
        speak_callback(response)
        return response

    # Default fallback
    speak_callback(response)
    return response
