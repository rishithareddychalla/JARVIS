


import speech_recognition as sr
import pyttsx3
from google import genai
import time
import webbrowser
import datetime
import os

# --- CONFIGURATION ---
API_KEY = 'AIzaSyCA5sYXo6zKcuZ-FwBsWyOSLnjOuuZfznY' 

print("--- STARTING JARVIS (Voice Fixed) ---")

# 1. Setup the Brain
try:
    client = genai.Client(api_key=API_KEY)
    
    sys_instruction = """
    You are JARVIS. 
    1. If asked to open a website, reply: [OPEN: url]
    2. If asked to open an app (Spotify, Notepad, etc.), reply: [LAUNCH: app_name]
    3. If asked for time, reply: [TIME]
    4. Keep answers short and conversational.
    """
    
    chat = client.chats.create(
        model="gemini-flash-latest", 
        config={"system_instruction": sys_instruction}
    )
    print("SUCCESS: Connected to Gemini.")
except Exception as e:
    print(f"CRITICAL ERROR: {e}")

def speak(text):
    """
    FIX: We initialize the engine INSIDE the function. 
    This prevents the 'speak once and stop' bug.
    """
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 170)  # Speed
        engine.setProperty('volume', 1.0) # Max Volume
        
        print(f"JARVIS: {text}")
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Voice Error: {e}")

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\nListening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5)
            text = r.recognize_google(audio)
            print(f"You: {text}")
            return text
        except:
            return None

# --- MAIN LOOP ---
if __name__ == "__main__":
    speak("Systems online. Voice engine is reset and ready.")

    while True:
        command = listen()
        
        if command:
            if "quit" in command.lower() or "exit" in command.lower():
                speak("Goodbye sir.")
                break
                
            try:
                response = chat.send_message(command)
                reply = response.text.strip()

                # --- ACTIONS ---
                if "[OPEN:" in reply:
                    url = reply.split("[OPEN:")[1].replace("]", "").strip()
                    speak(f"Opening {url}")
                    webbrowser.open(url)
                
                elif "[LAUNCH:" in reply:
                    app = reply.split("[LAUNCH:")[1].replace("]", "").strip().lower()
                    speak(f"Launching {app}")
                    
                    if "notepad" in app:
                        os.system("start notepad")
                    elif "calculator" in app:
                        os.system("start calc")
                    elif "spotify" in app:
                        # Try standard Spotify command
                        os.system("start spotify") 
                    elif "chrome" in app:
                        os.system("start chrome")
                    else:
                        speak("I am attempting to launch it, sir.")
                        os.system(f"start {app}")

                elif "[TIME]" in reply:
                    t = datetime.datetime.now().strftime("%I:%M %p")
                    speak(f"It is {t}")
                else:
                    speak(reply)
                
            except Exception as e:
                print(f"Error: {e}")
                speak("I encountered an error.")