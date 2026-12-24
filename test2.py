import speech_recognition as sr
import pyttsx3
import pyautogui
import time
import subprocess # For opening applications
import webbrowser # For web searches

# --- Initialization ---
engine = pyttsx3.init()
recognizer = sr.Recognizer()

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
        recognizer.adjust_for_ambient_noise(source, duration=1) # Adjust for noise
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio)
        print(f"You said: {command}")
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that. Could you please repeat?")
        return ""
    except sr.RequestError:
        speak("I'm having trouble connecting to the speech recognition service. Please check your internet connection.")
        return ""

# --- UI Automation Functions ---
def click_on_text(target_text_keyword):
    """
    Attempts to click on an element based on a keyword.
    Currently uses predefined images. For a real virtual assistant,
    consider integrating OCR (e.g., Tesseract) to click on *any* visible text.
    """
    predefined_elements = {
        "start": "start_button.png",
        "submit": "submit_button.png",
        "search": "search_button.png",
        "ok": "ok_button.png",
        "cancel": "cancel_button.png"
    }

    found = False
    for keyword, img_path in predefined_elements.items():
        if keyword in target_text_keyword: # Check if the keyword is in the spoken command
            try:
                # Use confidence for better matching, adjust as needed
                location = pyautogui.locateCenterOnScreen(img_path, confidence=0.7)
                if location:
                    pyautogui.moveTo(location, duration=0.2) # Move smoothly
                    pyautogui.click()
                    speak(f"Clicked on {keyword}.")
                    found = True
                    break
            except pyautogui.PyAutoGUIException as e:
                print(f"Error locating {img_path}: {e}")
                continue # Try next predefined element

    if not found:
        speak(f"I couldn't find an element related to '{target_text_keyword}' to click.")
        speak("Remember, for now I can only click on predefined buttons like start, submit, or search.")

def type_text(text_to_type):
    """Types the given text using keyboard simulation."""
    if text_to_type:
        pyautogui.write(text_to_type, interval=0.05) # Type with a small delay
        speak(f"Typed: {text_to_type}")
    else:
        speak("I don't have text to type.")

# --- System/Application Control Functions ---
def open_application(app_name):
    """Opens a specified application."""
    app_paths = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", # Example path
        "browser": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", # Another alias
        # Add more application paths as needed
        # You'll need to find the exact paths for applications on your system
    }

    app_name_lower = app_name.lower()
    if app_name_lower in app_paths:
        try:
            subprocess.Popen([app_paths[app_name_lower]])
            speak(f"Opening {app_name}.")
        except FileNotFoundError:
            speak(f"Sorry, I couldn't find {app_name}. Please make sure the path is correct.")
        except Exception as e:
            speak(f"An error occurred while trying to open {app_name}.")
            print(f"Error opening application: {e}")
    else:
        speak(f"I don't know how to open '{app_name}'. Please add its path to my configuration.")

def perform_web_search(query):
    """Performs a web search using the default browser."""
    if query:
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(search_url)
        speak(f"Searching the web for {query}.")
    else:
        speak("Please tell me what you want to search for.")

# --- Main Assistant Loop ---
def run_assistant():
    """Main loop for the virtual assistant."""
    speak("Hello! I am your personal virtual assistant. How can I help you today?")

    while True:
        command = listen()

        if not command:
            continue

        # --- Exit Commands ---
        if "exit" in command or "stop" in command or "shut down" in command:
            speak("Shutting down assistant. Goodbye!")
            break

        # --- Click Command ---
        elif "click" in command:
            # Extract what to click (e.g., "click the start button" -> "start button")
            target = command.replace("click the ", "").replace("click ", "").strip()
            if target:
                click_on_text(target)
            else:
                speak("What do you want me to click?")

        # --- Open Application Command ---
        elif "open" in command:
            app_to_open = command.replace("open ", "").strip()
            if app_to_open:
                open_application(app_to_open)
            else:
                speak("What application should I open?")

        # --- Type Command ---
        elif "type" in command:
            speak("What should I type?")
            text_to_type = listen() # Listen again for the text to type
            type_text(text_to_type)

        # --- Web Search Command ---
        elif "search for" in command:
            query = command.replace("search for ", "").strip()
            if query:
                perform_web_search(query)
            else:
                speak("What do you want me to search for?")

        elif "what is the time" in command or "tell me the time" in command:
            current_time = time.strftime("%I:%M %p")
            speak(f"The current time is {current_time}.")

        elif "hello" in command or "hi" in command:
            speak("Hello there! How can I assist you?")

        # --- Fallback/Unrecognized Command ---
        else:
            speak("I'm not sure how to handle that command yet. Can you please be more specific?")

if __name__ == "__main__":
    run_assistant()