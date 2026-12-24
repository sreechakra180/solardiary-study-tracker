import speech_recognition as sr
import pyttsx3
import pyautogui
import time

engine = pyttsx3.init()
recognizer = sr.Recognizer()

def speak(text):
    engine.say(text)
    engine.runAndWait()

def listen():
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio)
        print("You said:", command)
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Could not request results.")
        return ""

def click_on_text(text):
    try:
        # Take screenshot and search for image of the text
        screenshot = pyautogui.screenshot()
        screenshot.save("screen.png")

        # Use locateCenterOnScreen with confidence (only works with images, not raw text)
        # So you need a small image of the button text you want to click

        # Instead, use OCR method like pytesseract for advanced versions
        # For now, simple workaround: predefine known elements
        predefined = {
            "start": "start_button.png",
            "submit": "submit_button.png",
            "search": "search_button.png"
        }

        for keyword, img_path in predefined.items():
            if keyword in text:
                location = pyautogui.locateCenterOnScreen(img_path, confidence=0.8)
                if location:
                    pyautogui.moveTo(location)
                    pyautogui.click()
                    speak(f"Clicked on {keyword}")
                    return
        speak("Couldn't find what you asked to click.")
    except Exception as e:
        speak("Something went wrong.")
        print(e)

# 🔁 Main loop
while True:
    speak("What should I click?")
    command = listen()
    if command:
        if "exit" in command or "stop" in command:
            speak("Shutting down assistant.")
            break
        elif "click" in command:
            click_on_text(command)
        else:
            speak("Say 'click' followed by the element name.")
