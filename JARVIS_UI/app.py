from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pyttsx3
from google import genai
import os
import webbrowser
import datetime
import threading

# --- CONFIGURATION ---
API_KEY = 'AIzaSyCA5sYXo6zKcuZ-FwBsWyOSLnjOuuZfznY'  # <--- PASTE KEY HERE

app = Flask(__name__)
CORS(app)

# --- INITIALIZE GEMINI ---
try:
    client = genai.Client(api_key=API_KEY)
    sys_instruction = """
    You are JARVIS. 
    1. If asked to open a website, reply: [OPEN: url]
    2. If asked to open an app (Spotify, Notepad, etc.), reply: [LAUNCH: app_name]
    3. If asked for time, reply: [TIME]
    4. Keep answers short, professional, and conversational.
    """
    chat = client.chats.create(model="gemini-flash-latest", config={"system_instruction": sys_instruction})
    print("SUCCESS: Gemini Connected")
except Exception as e:
    print(f"Gemini Error: {e}")

# --- VOICE SETUP ---
voice_lock = threading.Lock()

def speak(text):
    def run_speak():
        with voice_lock:
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 170)
                engine.say(text)
                engine.runAndWait()
            except:
                pass
    thread = threading.Thread(target=run_speak)
    thread.start()

# --- ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process_command', methods=['POST'])
def process_command():
    data = request.get_json()
    user_command = data.get('command')
    print(f"UI Received: {user_command}")

    if not user_command:
        return jsonify({"reply": "I didn't hear anything."})

    try:
        response = chat.send_message(user_command)
        reply = response.text.strip()
        final_reply = reply

        if "[OPEN:" in reply:
            url = reply.split("[OPEN:")[1].replace("]", "").strip()
            final_reply = f"Opening {url}"
            speak(final_reply)
            webbrowser.open(url)
            
        elif "[LAUNCH:" in reply:
            app_name = reply.split("[LAUNCH:")[1].replace("]", "").strip().lower()
            final_reply = f"Launching {app_name}"
            speak(final_reply)
            if "spotify" in app_name: os.system("start spotify")
            elif "notepad" in app_name: os.system("start notepad")
            elif "chrome" in app_name: os.system("start chrome")
            else: os.system(f"start {app_name}")

        elif "[TIME]" in reply:
            t = datetime.datetime.now().strftime("%I:%M %p")
            final_reply = f"The time is {t}"
            speak(final_reply)
        
        else:
            speak(reply)

        return jsonify({"reply": final_reply})

    except Exception as e:
        print(e)
        return jsonify({"reply": "Error processing command."})

if __name__ == '__main__':
    speak("System initialized.")
    app.run(host='0.0.0.0', port=5000)