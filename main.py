import speech_recognition as sr
import pyttsx3
import threading
from gui import AssistantPopup
from commands import process_command


# Initialize TTS engine with optimizations
engine = pyttsx3.init()
engine.setProperty('rate', 180)  # Faster speech rate
engine.setProperty('volume', 0.9)

# Thread lock for pyttsx3 to prevent concurrent access
speak_lock = threading.Lock()

def speak(text):
    """Thread-safe text-to-speech"""
    with speak_lock:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"⚠️ TTS Error: {e}")

session_active = False  # Global for session mode
processing = False  # Prevent overlapping commands


def push_to_talk(popup):
    """Run a single-shot listen/process cycle triggered by push-to-talk button."""
    def _worker():
        global processing
        if processing:
            return
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 4000
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 0.6
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                popup.update_status("Listening (push-to-talk)...")
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)

            try:
                speech_text= str(recognizer.recognize_google(audio, language='en-US'))
                text=speech_text.lower()
                print("📝 (push-to-talk) Heard:", text)
            except sr.UnknownValueError:
                popup.update_status("Didn't catch that")
                return
            except sr.RequestError:
                popup.update_status("Recognition service error")
                return

            processing = True
            popup.update_status("Processing...")
            try:
                response = process_command(text, speak)
                popup.show_response(response)
                popup.update_status("Listening...")
            except Exception as e:
                print(f"❌ Command error: {e}")
                speak("Sorry, an error occurred")
            finally:
                processing = False

        except Exception as e:
            print("Push-to-talk listen error:", e)
            popup.update_status("Error during listening")

    threading.Thread(target=_worker, daemon=True).start()

def listen_loop(popup):
    global session_active, processing
    recognizer = sr.Recognizer()
    
    # Optimize recognizer settings for faster recognition
    recognizer.energy_threshold = 4000  # Adjust based on your mic
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.6  # Shorter pause = faster recognition
    
    microphone = sr.Microphone()
    
    print("🎤 Listening for wake word 'hey nova'...")
    
    with microphone as source:
        # Quick ambient noise adjustment
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        while True:
            try:
                # Shorter timeout and phrase limit for faster response
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=4)
                
                # Skip if already processing a command
                if processing:
                    continue
                
                # Use faster recognition with timeout
                try:
                    speech_text = str(recognizer.recognize_google(audio, language='en-US'))
                    text=speech_text.lower()
                    print(f"📝 Heard: {text}")
                except sr.UnknownValueError:
                    if session_active:
                        popup.update_status("Didn't catch that...")
                    continue
                except sr.RequestError:
                    print("❌ Recognition service error")
                    continue
                
                # WAKE WORD DETECTION
                if not session_active:
                    if "hey nova" in text or "nova" in text:
                        session_active = True
                        speak("Yes, I'm listening")
                        popup.show()
                        popup.update_status("I'm listening...")
                    continue
                
                # SESSION ACTIVE - PROCESS COMMANDS
                if session_active:
                    # Exit commands
                    if any(word in text for word in ['exit', 'bye', 'goodbye', 'stop listening']):
                        session_active = False
                        speak("Goodbye")
                        popup.hide()
                        print("🎤 Listening for wake word 'hey nova'...")
                        continue
                    
                    # Process command DIRECTLY (no threading for instant speech)
                    processing = True
                    popup.update_status("Processing...")
                    
                    try:
                        response = process_command(text, speak)
                        popup.show_response(response)
                        popup.update_status("Listening...")
                    except Exception as e:
                        print(f"❌ Command error: {str(e)}")
                        speak("Sorry, an error occurred")
                    finally:
                        processing = False
                
            except sr.WaitTimeoutError:
                # Timeout is normal, just continue listening
                continue
            except KeyboardInterrupt:
                print("\n👋 Shutting down...")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                if session_active:
                    speak("An error occurred")
                processing = False

def main():
    print("🚀 Starting Nova AI Assistant...")
    # create popup and attach push-to-talk handler
    popup = AssistantPopup(speak)
    # attach push-to-talk callback that captures the popup instance
    popup.push_to_talk_callback = lambda: push_to_talk(popup)   

    # Start listening in background thread
    listen_thread = threading.Thread(target=listen_loop, args=(popup,), daemon=True)
    listen_thread.start()
    
    print("✅ Assistant ready!")
    
    # Run GUI (blocking)
    popup.run()

if __name__ == "__main__":
    main()