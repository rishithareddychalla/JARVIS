
import speech_recognition as sr
import pyttsx3
from google import genai
import time
import webbrowser
import datetime

# --- CONFIGURATION ---
API_KEY = 'AIzaSyDQk4dFSznA5oFMEjbKvhzdoRZbytfNYf4' 

print("--- STARTING JARVIS (Standard Mode) ---")

# 1. Setup the Brain
try:
    client = genai.Client(api_key=API_KEY)
    
    # "gemini-flash-latest" is the safest alias. It automatically picks the 
    # best 1.5 Flash model available to your account.
    chat = client.chats.create(
        model="gemini-flash-latest", 
        config={
            "system_instruction": "You are JARVIS. If asked to open a website, reply ONLY with [OPEN: url]. If asked for time, reply [TIME]. Otherwise, keep answers short."
        }
    )
    print("SUCCESS: Connected to Gemini (Standard Mode).")
except Exception as e:
    print(f"CRITICAL ERROR connecting to Gemini: {e}")

# 2. Setup the Voice
engine = pyttsx3.init()
engine.setProperty('rate', 170)

def speak(text):
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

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
    speak("Systems online. Standard mode active.")

    while True:
        command = listen()
        
        if command:
            if "quit" in command.lower() or "exit" in command.lower():
                speak("Goodbye sir.")
                break
                
            try:
                # Ask Gemini
                response = chat.send_message(command)
                reply = response.text.strip()

                # --- COMMANDS ---
                if "[OPEN:" in reply:
                    url = reply.split("[OPEN:")[1].replace("]", "").strip()
                    speak(f"Opening {url}")
                    webbrowser.open(url)
                elif "[TIME]" in reply:
                    t = datetime.datetime.now().strftime("%I:%M %p")
                    speak(f"It is {t}")
                else:
                    speak(reply)
                
            except Exception as e:
                # If this prints "429" again, your API key is completely blocked
                print(f"Error: {e}")
                speak("I am having trouble connecting, sir.")
                time.sleep(2)