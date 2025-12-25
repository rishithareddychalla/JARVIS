from google import genai

API_KEY = 'AIzaSyDQk4dFSznA5oFMEjbKvhzdoRZbytfNYf4'
client = genai.Client(api_key=API_KEY)

print("Checking available models...")
try:
    # This fetches the list of models your key can access
    for model in client.models.list():
        print(f"Found: {model.name}")
except Exception as e:
    print(f"Error: {e}")