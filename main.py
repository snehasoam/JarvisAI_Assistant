# jarvis_full_system.py
import os
import datetime
import time
import webbrowser
import pyttsx3
import speech_recognition as sr
import pickle
import random
import numpy as np
import psutil
import torch
import torch.nn as nn
import json
from sklearn.preprocessing import LabelEncoder
import subprocess

# ---------------- Paths ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INTENTS_FILE = os.path.join(BASE_DIR, "intents.json")
MODEL_FILE = os.path.join(BASE_DIR, "chat_model.pth")
VECTORIZER_FILE = os.path.join(BASE_DIR, "vectorizer.pkl")
LABEL_ENCODER_FILE = os.path.join(BASE_DIR, "label_encoder.pkl")

# ---------------- Load Files ----------------
with open(INTENTS_FILE, "r", encoding="utf-8") as f:
    intents = json.load(f)
with open(VECTORIZER_FILE, "rb") as f:
    vectorizer = pickle.load(f)
with open(LABEL_ENCODER_FILE, "rb") as f:
    label_encoder = pickle.load(f)

# ---------------- Chat Model ----------------
class ChatNet(nn.Module):
    def __init__(self, input_size, hidden_size, output_size):
        super(ChatNet, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, output_size)
    def forward(self, x):
        out = self.fc1(x)
        out = self.relu(out)
        out = self.fc2(out)
        return out

input_size = len(vectorizer.get_feature_names_out())
hidden_size = 8
output_size = len(label_encoder.classes_)

model = ChatNet(input_size, hidden_size, output_size)
model.load_state_dict(torch.load(MODEL_FILE))
model.eval()
print("[INFO] Chat model loaded successfully.")

# ---------------- Voice Engine ----------------
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

def speak(text):
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()

def listen_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("[INFO] Listening...")
        audio = r.listen(source, timeout=5)
    try:
        query = r.recognize_google(audio, language='en-in')
        print(f"You said: {query}")
        return query.lower()
    except:
        return "None"

# ---------------- Chatbot ----------------
def chat_response(user_input):
    X_input = vectorizer.transform([user_input]).toarray()
    X_input = torch.tensor(X_input, dtype=torch.float32)
    outputs = model(X_input)
    _, predicted = torch.max(outputs, dim=1)
    tag = label_encoder.inverse_transform(predicted.numpy())[0]
    for intent in intents['intents']:
        if intent['tag'] == tag:
            response = random.choice(intent['responses'])
            speak(response)
            return
    speak("Sorry, I don't understand that.")

# ---------------- System Control ----------------
def open_app(query):
    apps = {"calculator":"calc","notepad":"notepad","paint":"mspaint","chrome":"chrome"}
    for app in apps:
        if app in query:
            speak(f"Opening {app}")
            try:
                os.startfile(f"C:\\Windows\\System32\\{apps[app]}.exe")
            except Exception as e:
                speak(f"Failed to open {app}: {e}")

def close_app(query):
    apps = {"calculator":"calc.exe","notepad":"notepad.exe","paint":"mspaint.exe","chrome":"chrome.exe"}
    for app in apps:
        if app in query:
            speak(f"Closing {app}")
            try:
                os.system(f"taskkill /f /im {apps[app]}")
            except Exception as e:
                speak(f"Failed to close {app}: {e}")

def open_camera():
    speak("Opening camera")
    try:
        os.system("start microsoft.windows.camera:")
    except Exception as e:
        speak(f"Failed to open camera: {e}")

# ---------------- Website Control ----------------
def open_website(query):
    sites = {
        "facebook":"https://www.facebook.com/",
        "whatsapp":"https://web.whatsapp.com/",
        "instagram":"https://www.instagram.com/",
        "discord":"https://discord.com/",
        "youtube":"https://www.youtube.com/"
    }
    for site in sites:
        if site in query:
            speak(f"Opening {site}")
            webbrowser.open(sites[site])
            return
    speak("Website not found.")

# ---------------- System Info ----------------
def system_status():
    cpu = psutil.cpu_percent()
    battery = psutil.sensors_battery()
    battery_percent = battery.percent if battery else "N/A"
    speak(f"CPU usage is {cpu}% and battery is {battery_percent}%")
    if battery and battery.percent < 20:
        speak("Please connect your charger soon.")

# ---------------- Web Search ----------------
def search_web():
    speak("What should I search?")
    query = listen_command()
    if query != "None":
        webbrowser.open(f"https://www.google.com/search?q={query}")

# ---------------- Power Options ----------------
def power_control(query):
    if "shutdown" in query:
        speak("Shutting down the system")
        os.system("shutdown /s /t 5")
    elif "restart" in query:
        speak("Restarting the system")
        os.system("shutdown /r /t 5")
    elif "lock" in query:
        speak("Locking the system")
        os.system("rundll32.exe user32.dll,LockWorkStation")

# ---------------- Date & Greeting ----------------
def get_day_name():
    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    return days[datetime.datetime.today().weekday()]

def wish_me():
    hour = datetime.datetime.now().hour
    time_str = time.strftime("%I:%M %p")
    day_name = get_day_name()
    if hour < 12: greet = "Good morning"
    elif hour < 16: greet = "Good afternoon"
    else: greet = "Good evening"
    speak(f"{greet}! Today is {day_name} and the time is {time_str}.")

# ---------------- Main Loop ----------------
if __name__ == "__main__":
    wish_me()
    speak("I am Jarvis, your AI assistant. How can I help you today?")

    while True:
        query = listen_command()
        if query == "None":
            query = input("You: ").lower()
        if "exit" in query or "quit" in query:
            speak("Goodbye! Have a nice day.")
            break
        elif any(word in query for word in ["facebook","whatsapp","instagram","discord","youtube"]):
            open_website(query)
        elif any(word in query for word in ["calculator","notepad","paint","chrome"]):
            if "open" in query:
                open_app(query)
            elif "close" in query:
                close_app(query)
        elif "camera" in query:
            open_camera()
        elif "cpu" in query or "battery" in query or "system" in query:
            system_status()
        elif "search" in query or "google" in query:
            search_web()
        elif any(word in query for word in ["shutdown","restart","lock"]):
            power_control(query)
        else:
            chat_response(query)
