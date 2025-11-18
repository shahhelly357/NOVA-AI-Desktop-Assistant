# Nova Command Cheat Sheet

Friendly guide to every command I could find in the project code (`commands.py`, `data/kb.json`, reminder and todo helpers). Say the blue text (the "Trigger example") and the assistant replies like the green text (the "Typical reply"). Swap in your own words as needed—the logic looks for the intent, not an exact phrase.

| Feature | Trigger example | Typical reply | Notes |
| --- | --- | --- | --- |
| Saved answers (FAQ) | `who built you` | `I was created by ...` | Looks up an exact match inside `data/kb.json`. Edit that file to add more Q&A pairs. |
| Jokes | `tell me a joke` | `Why don't scientists trust atoms?...` | First tries icanhazdadjoke.com; falls back to a small list if offline. |
| Summaries | `summarize This is a long paragraph...` | `This is a long paragraph.` | If an OpenAI key exists, it asks GPT for a nicer summary; otherwise it grabs the first sentence from what you said. |
| Reminders | `remind me tomorrow at 6pm to call mom` | `Reminder saved for 2025-11-19T12:30:00+00:00` | Uses `dateparser` when available. Stores reminders in `data/reminders.json`. Without a time, answer is `Reminder saved (no time detected)...`. |
| Timers | `set a timer for 10 minutes` | `Set a timer for 10 minutes.` | Internally just another reminder scheduled X seconds in the future. |
| Add to-do | `add buy milk to my todo list` | `Added to your to-do list.` | Deduplicates exact task text (case-insensitive). All tasks live in `data/todo.json`. |
| Show to-dos | `show my tasks` | `Your tasks are: buy milk; pay rent` | Reads the last ten tasks from `data/todo.json`. Says `You have no tasks.` when empty. |
| Open apps | `open chrome` | `Opened chrome` | Uses Windows key search first. If that fails it hunts for executables (Chrome, WhatsApp, Notepad, Calculator, VS Code, Spotify, Word, Excel, PowerPoint, Edge, File Explorer) or opens URLs. Keeps track of the current app. |
| New Notepad file | `open new notepad file` | `New Notepad file opened` | Shortcut for launching Notepad directly. |
| Write text | `write hello world` | `Written: hello world` | Opens Notepad if it is not already active, then types the text. |
| Save text | `save as meeting-notes` | `Saved as meeting-notes.txt` | Uses `Ctrl+S`, adds `.txt` if missing. Only works when Notepad is the current app. |
| Close apps | `close chrome` | `Closed chrome` | Runs `taskkill` on the matching process (`chrome.exe`, `notepad.exe`, etc.). If nothing matches, you hear `chrome is not running` or `Could not close chrome`. |
| Math (add/subtract/multiply/divide) | `add 12 and 8` | `The result of addition is 20 - Displayed in calculator` | Parses digits and number words, runs the Windows Calculator UI for visual feedback, and speaks the result. Division by zero yields `Cannot divide by zero`. |
| Date | `what's the date` | `Today is November 18, 2025` | Uses your system clock. |
| Time | `what's the time` | `The time is 03:42 PM` | Uses your system clock. |
| Weather | `what's the weather in Delhi` | `Weather in Delhi: clear sky, 30 degrees Celsius` | Calls OpenWeather. If the API key in `config.py` is missing or bad you'll hear `Weather API key is missing or invalid...`. Network failures reply with `Could not fetch weather data due to network issues`. |
| Tell me something else | Anything not matching above | `Sorry, I didn't understand that command.` | This is the fallback response when no handler activates. |

### Tips in very plain words
- You can ask the assistant in everyday language; it looks for keywords like `joke`, `summarize`, `remind`, `timer`, `open`, `close`, `write`, `save`, `time`, `date`, `weather`.
- Task and reminder info sticks around between runs because it is saved inside the `data` folder.
- If something does not open or close, expect a friendly error message telling you whether the app was missing, already closed, or the key needed setup.
- To teach it new fast answers, edit `data/kb.json` and add `"your question": "the answer"` pairs—then asking that exact wording will trigger the stored reply.

