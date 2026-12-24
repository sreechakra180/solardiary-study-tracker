import speech_recognition as sr
import pyttsx3
import pyautogui
import time
import subprocess
import webbrowser
import os # For system commands like killing processes

# --- Initialization ---
engine = pyttsx3.init()
recognizer = sr.Recognizer()

# --- Configuration (Adjust as needed) ---
# Add common application names and their exact process names/paths here.
# You'll need to find the process name for closing (e.g., 'chrome.exe' for Chrome).
# For opening, provide the full path if it's not in your system's PATH.
APP_CONFIG = {
    "notepad": {"path": "notepad.exe", "process_name": "notepad.exe"},
    "calculator": {"path": "calc.exe", "process_name": "CalculatorApp.exe"}, # Modern Windows Calc
    "chrome": {"path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "process_name": "chrome.exe"},
    "browser": {"path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "process_name": "chrome.exe"},
    "firefox": {"path": "C:\\Program Files\\Mozilla Firefox\\firefox.exe", "process_name": "firefox.exe"},
    "word": {"path": "C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE", "process_name": "WINWORD.EXE"}, # Example for MS Word
    "excel": {"path": "C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE", "process_name": "EXCEL.EXE"}, # Example for MS Excel
    # Add more apps: "app_keyword": {"path": "full\\path\\to\\app.exe", "process_name": "app_process.exe"}
}

# --- Voice Output Function ---
def speak(text):
    """Converts text to speech."""
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()

# --- Voice Input Function ---
def listen():
    """Listens for voice commands from the user."""
    with sr.Microphone() as source:
        print("Listening for your command...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8) # Added timeout
        except sr.WaitTimeoutError:
            print("No speech detected after timeout.")
            return ""

    try:
        command = recognizer.recognize_google(audio, language="en-IN") # Specify Indian English
        print(f"You said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that. Could you please repeat?")
        return ""
    except sr.RequestError:
        speak("I'm having trouble connecting to the speech recognition service. Please check your internet connection.")
        return ""

# --- UI Automation Functions ---
def click_on_element(target_text_keyword):
    """
    Attempts to click on an element based on a keyword.
    Requires predefined image files for now (e.g., "start_button.png").
    """
    predefined_elements = {
        "start": "start_button.png",
        "submit": "submit_button.png",
        "search": "search_button.png",
        "ok": "ok_button.png",
        "cancel": "cancel_button.png",
        "next": "next_button.png",
        "back": "back_button.png"
    }

    found = False
    for keyword, img_path in predefined_elements.items():
        if keyword in target_text_keyword:
            try:
                # Adjust confidence based on your screenshot quality
                location = pyautogui.locateCenterOnScreen(img_path, confidence=0.7)
                if location:
                    pyautogui.moveTo(location, duration=0.2)
                    pyautogui.click()
                    speak(f"Clicked on {keyword}.")
                    found = True
                    break
            except pyautogui.PyAutoGUIException as e:
                print(f"Error locating {img_path}: {e}")
                speak(f"Couldn't find the {keyword} button on screen.")
                continue

    if not found:
        speak(f"I couldn't find an element related to '{target_text_keyword}' to click.")

def type_text(text_to_type):
    """Types the given text using keyboard simulation."""
    if text_to_type:
        speak(f"Typing: {text_to_type}")
        pyautogui.write(text_to_type, interval=0.05)
    else:
        speak("I don't have text to type.")

def press_key(key_name):
    """Presses a specific keyboard key (e.g., 'enter', 'esc', 'f5')."""
    try:
        pyautogui.press(key_name)
        speak(f"Pressed the {key_name} key.")
    except Exception as e:
        speak(f"Sorry, I couldn't press the {key_name} key.")
        print(f"Error pressing key: {e}")

# --- System/Application Control Functions ---
def open_application(app_name):
    """Opens a specified application based on APP_CONFIG."""
    app_info = APP_CONFIG.get(app_name.lower())
    if app_info and "path" in app_info:
        try:
            subprocess.Popen([app_info["path"]])
            speak(f"Opening {app_name}.")
            time.sleep(2) # Give app time to open
        except FileNotFoundError:
            speak(f"Sorry, I couldn't find {app_name}. Please make sure its path is correct in my configuration.")
        except Exception as e:
            speak(f"An error occurred while trying to open {app_name}.")
            print(f"Error opening application: {e}")
    else:
        speak(f"I don't know how to open '{app_name}'. Please add it to my configuration.")

def close_application(app_name):
    """Closes a specified application based on APP_CONFIG."""
    app_info = APP_CONFIG.get(app_name.lower())
    if app_info and "process_name" in app_info:
        try:
            # Taskkill command for Windows
            os.system(f"taskkill /f /im {app_info['process_name']}")
            speak(f"Closing {app_name}.")
        except Exception as e:
            speak(f"An error occurred while trying to close {app_name}.")
            print(f"Error closing application: {e}")
    else:
        speak(f"I don't know how to close '{app_name}'. Please add its process name to my configuration.")

def perform_web_search(query):
    """Performs a web search using the default browser."""
    if query:
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(search_url)
        speak(f"Searching the web for {query}.")
    else:
        speak("Please tell me what you want to search for.")

# --- Information Retrieval Functions ---
def tell_time():
    """Tells the current time."""
    current_time = time.strftime("%I:%M %p")
    speak(f"The current time is {current_time}.")

def tell_date():
    """Tells the current date."""
    current_date = time.strftime("%A, %B %d, %Y")
    speak(f"Today is {current_date}.")

# --- Main Assistant Loop ---
def run_assistant():
    """Main loop for the virtual assistant."""
    speak("Hello! I am your personal virtual assistant. How can I help you today?")

    while True:
        command = listen()

        if not command:
            continue

        # --- Basic/General Commands ---
        if "hello" in command or "hi" in command:
            speak("Hello there! How can I assist you?")
        elif "how are you" in command:
            speak("I'm functioning perfectly, thank you for asking!")
        elif "what is the time" in command or "tell me the time" in command:
            tell_time()
        elif "what is the date" in command or "tell me the date" in command:
            tell_date()

        # --- Application Control Commands ---
        elif "open" in command:
            app_to_open = command.replace("open ", "").strip()
            open_application(app_to_open)
        elif "close" in command:
            app_to_close = command.replace("close ", "").strip()
            close_application(app_to_close)

        # --- UI Automation Commands ---
        elif "click" in command:
            target = command.replace("click the ", "").replace("click ", "").strip()
            click_on_element(target)
        elif "type" in command:
            speak("What should I type?")
            text_to_type = listen() # Listen again for the text to type
            if text_to_type:
                type_text(text_to_type)
            else:
                speak("No text received to type.")
        elif "press" in command:
            key_to_press = command.replace("press ", "").strip()
            if key_to_press:
                press_key(key_to_press)
            else:
                speak("What key should I press?")
        elif "scroll down" in command:
            pyautogui.scroll(-500) # Scroll down 500 units
            speak("Scrolled down.")
        elif "scroll up" in command:
            pyautogui.scroll(500) # Scroll up 500 units
            speak("Scrolled up.")

        # --- Web Interaction Commands ---
        elif "search for" in command or "google" in command:
            query = command.replace("search for ", "").replace("google ", "").strip()
            if query:
                perform_web_search(query)
            else:
                speak("Please tell me what you want to search for.")

        # --- Advanced Use Cases (Conceptual) ---
        # These require more complex logic and potentially external APIs/libraries
        elif "create a reminder" in command:
            speak("I can help with that! What's the reminder about and when should it be set?")
            # Example: Integrate with a reminder API or local file system
            # reminder_details = listen()
            # save_reminder(reminder_details)
            # speak("Reminder set!")
        elif "summarize this page" in command:
            speak("I can't directly read the content of your current browser page yet, but this is a feature I could learn!")
            # Example: Requires web scraping or browser extension integration

        # --- Exit Commands ---
        elif "exit" in command or "stop" in command or "shut down" in command or "goodbye" in command:
            speak("Shutting down assistant. Goodbye! Have a great day.")
            break

        # --- Fallback/Unrecognized Command ---
        else:
            speak("I'm not sure how to handle that command yet. Can you please be more specific or try a different command?")

if __name__ == "__main__":
    run_assistant()