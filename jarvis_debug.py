import speech_recognition as sr
import pyttsx3
from google import genai
import time
import webbrowser
import datetime

# --- CONFIGURATION ---
API_KEY = 'PASTE_YOUR_API_KEY_HERE' 

# 1. Setup the Brain
print("--- CONNECTING TO GEMINI ---")
try:
    client = genai.Client(api_key=API_KEY)
    
    # Simplified instructions to rule out confusion
    sys_instruction = "You are JARVIS. Answer concisely. If asked to open a website, reply with [OPEN: url]."
    
    chat = client.chats.create(
        model="gemini-2.0-flash-lite-preview-02-05",
        config={"system_instruction": sys_instruction}
    )
    print("SUCCESS: Connected to Gemini.")
except Exception as e:
    print(f"CRITICAL ERROR connecting to Gemini: {e}")

# 2. Setup the Voice
engine = pyttsx3.init()

def speak(text):
    print(f"JARVIS SPEAKING: {text}") # Debug print
    engine.say(text)
    engine.runAndWait()

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n[DEBUG] Listening for sound...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5)
            print("[DEBUG] Audio captured. Sending to Google Speech API...")
            text = r.recognize_google(audio)
            print(f"--> YOU SAID: '{text}'")
            return text
        except sr.UnknownValueError:
            print("[DEBUG] Heard sound, but could not understand words.")
            return None
        except sr.WaitTimeoutError:
            print("[DEBUG] No sound heard (Timeout).")
            return None
        except Exception as e:
            print(f"[DEBUG] Microphone Error: {e}")
            return None

# --- MAIN LOOP ---
if __name__ == "__main__":
    speak("Debug mode online.")

    while True:
        command = listen()
        
        if command:
            try:
                print(f"[DEBUG] Sending to Gemini: {command}")
                response = chat.send_message(command)
                reply = response.text
                
                print(f"[DEBUG] RAW RESPONSE FROM AI: {reply}") # <--- THIS IS KEY

                if not reply:
                    print("[ERROR] The AI returned an empty string!")
                    continue

                # Clean reply
                reply = reply.strip()

                if "[OPEN:" in reply:
                    url = reply.split("[OPEN:")[1].replace("]", "").strip()
                    speak(f"Opening {url}")
                    webbrowser.open(url)
                else:
                    speak(reply)
                
            except Exception as e:
                print(f"CRITICAL ERROR in Loop: {e}")
                speak("I crashed, sir.")
