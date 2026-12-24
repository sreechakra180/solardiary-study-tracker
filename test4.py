import speech_recognition as sr
import pyttsx3
import pyautogui
import subprocess
import webbrowser
import os
import time

# --- Initialization ---
engine = pyttsx3.init()
recognizer = sr.Recognizer()

# --- App Config ---
APP_CONFIG = {
    "notepad": {"path": "notepad.exe", "process_name": "notepad.exe"},
    "calculator": {"path": "calc.exe", "process_name": "CalculatorApp.exe"},
    "chrome": {"path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "process_name": "chrome.exe"},
    "word": {"path": "C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE", "process_name": "WINWORD.EXE"},
    "excel": {"path": "C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE", "process_name": "EXCEL.EXE"}
}

# --- Speak ---
def speak(text):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# --- Listen ---
def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            print("Listening...")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            command = recognizer.recognize_google(audio, language="en-IN")
            print("You said:", command)
            return command.lower()
        except:
            return ""

# --- Click Elements ---
def click_on_element(text):
    buttons = {
        "start": "start_button.png",
        "submit": "submit_button.png",
        "search": "search_button.png",
        "ok": "ok_button.png",
        "cancel": "cancel_button.png",
        "next": "next_button.png",
        "back": "back_button.png"
    }
    for keyword, image in buttons.items():
        if keyword in text:
            location = pyautogui.locateCenterOnScreen(image, confidence=0.7)
            if location:
                pyautogui.moveTo(location, duration=0.2)
                pyautogui.click()
                speak(f"Clicked on {keyword}")
                return
    speak(f"I couldn't find anything related to {text}")

# --- Type Text ---
def type_text(text):
    pyautogui.write(text, interval=0.05)
    speak("Typing done.")

# --- Press Key ---
def press_key(key):
    pyautogui.press(key)
    speak(f"Pressed {key}.")

# --- Open Application ---
def open_app(app):
    info = APP_CONFIG.get(app)
    if info:
        try:
            subprocess.Popen([info["path"]])
            speak(f"Opening {app}")
        except:
            speak("Couldn't open it.")
    else:
        speak(f"{app} is not configured.")

# --- Close Application ---
def close_app(app):
    info = APP_CONFIG.get(app)
    if info:
        os.system(f"taskkill /f /im {info['process_name']}")
        speak(f"Closed {app}")
    else:
        speak(f"{app} is not configured.")

# --- Perform Web Search ---
def perform_web_search(query):
    if query:
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        speak(f"Searching for {query}")

# --- Play YouTube Song ---
def play_song_on_youtube(song):
    url = f"https://www.youtube.com/results?search_query={song.replace(' ', '+')}"
    webbrowser.open(url)
    speak(f"Playing {song} on YouTube")

# --- Take Screenshot ---
def take_screenshot():
    screenshot = pyautogui.screenshot()
    filename = f"screenshot_{int(time.time())}.png"
    screenshot.save(filename)
    speak(f"Screenshot saved as {filename}")

# --- Note Taking ---
def take_note():
    speak("What should I note?")
    note = listen()
    if note:
        with open("notes.txt", "a") as f:
            f.write(note + "\n")
        speak("Note saved.")

# --- Create Calendar Event ---
def create_calendar_event():
    speak("What is the event title?")
    title = listen()
    speak("When is it?")
    datetime_info = listen()
    if title and datetime_info:
        with open("calendar_events.txt", "a") as f:
            f.write(f"{title} | {datetime_info}\n")
        speak("Event saved.")

# --- Open Folder/File ---
def open_folder_or_file(path):
    if os.path.exists(path):
        os.startfile(path)
        speak("Opened it.")
    else:
        speak("Path not found.")

# --- Time & Date ---
def tell_time():
    speak("Current time is " + time.strftime("%I:%M %p"))

def tell_date():
    speak("Today is " + time.strftime("%A, %B %d, %Y"))

# --- Main Loop ---
def run_assistant():
    speak("Assistant ready. How can I help you?")

    while True:
        command = listen()

        if not command:
            continue

        # Greetings
        if "hello" in command or "hi" in command:
            speak("Hi! How can I assist?")
        elif "how are you" in command:
            speak("I'm great!")

        # Time & Date
        elif "time" in command:
            tell_time()
        elif "date" in command:
            tell_date()

        # Apps
        elif "open" in command:
            app = command.replace("open ", "")
            open_app(app)
        elif "close" in command:
            app = command.replace("close ", "")
            close_app(app)

        # Clicking
        elif "click" in command:
            click_on_element(command)

        # Typing
        elif "type" in command:
            speak("What should I type?")
            to_type = listen()
            type_text(to_type)

        # Press key
        elif "press" in command:
            key = command.replace("press ", "")
            press_key(key)

        # Scrolling
        elif "scroll down" in command:
            pyautogui.scroll(-500)
            speak("Scrolled down.")
        elif "scroll up" in command:
            pyautogui.scroll(500)
            speak("Scrolled up.")

        # Search
        elif "search for" in command or "google" in command:
            query = command.replace("search for ", "").replace("google ", "")
            perform_web_search(query)

        # YouTube
        elif "play song" in command or "play music" in command:
            song = command.replace("play song", "").replace("play music", "")
            play_song_on_youtube(song)

        # Screenshot
        elif "screenshot" in command:
            take_screenshot()

        # Notes
        elif "note" in command:
            take_note()

        # Event
        elif "create event" in command:
            create_calendar_event()

        # File open
        elif "open folder" in command or "open file" in command:
            speak("Please say the full path.")
            path = listen()
            open_folder_or_file(path)

        # Exit
        elif "exit" in command or "stop" in command or "goodbye" in command:
            speak("Goodbye!")
            break

        # Unknown
        else:
            speak("Sorry, I didn't understand that.")

if __name__ == "__main__":
    run_assistant()
