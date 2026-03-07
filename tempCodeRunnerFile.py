import speech_recognition as sr
import pyttsx3
from groq import Groq
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# Initialize speech recognition
recognizer = sr.Recognizer()
microphone = sr.Microphone()

# Initialize text-to-speech
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # Speech speed

# Conversation memory
conversation_history = []
last_response_time = time.time()
emotion_state = "neutral"

def detect_emotion(text):
    """Simple emotion detection based on keywords"""
    text = text.lower()
    if any(word in text for word in ["sad", "unhappy", "down", "depressed", "cry"]):
        return "sad"
    elif any(word in text for word in ["angry", "mad", "frustrated", "annoyed", "upset"]):
        return "angry"
    elif any(word in text for word in ["happy", "excited", "great", "awesome", "love"]):
        return "happy"
    return "neutral"

def adjust_tts_for_emotion(emotion):
    """Adjust TTS parameters based on emotion"""
    if emotion == "sad":
        engine.setProperty('rate', 120)
        engine.setProperty('volume', 0.8)
    elif emotion == "angry":
        engine.setProperty('rate', 170)
        engine.setProperty('volume', 0.9)
    elif emotion == "happy":
        engine.setProperty('rate', 160)
        engine.setProperty('volume', 1.0)
    else:  # neutral
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 0.85)

def speak(text):
    """Convert text to speech with emotion adjustment"""
    global emotion_state
    adjust_tts_for_emotion(emotion_state)
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()

def get_groq_response(prompt):
    """Get response from Groq API with emotional intelligence"""
    global emotion_state, conversation_history
    
    # Add system prompt with emotional intelligence instructions
    system_prompt = """You are an emotionally intelligent talking companion. 
    Respond naturally to the user's emotional state:
    - If user seems sad: be comforting and empathetic
    - If user seems angry: be calm and validating
    - If user seems happy: be energetic and playful
    - If neutral: be casual and friendly
    Always maintain natural conversation flow with follow-up questions.
    Never mention you're an AI."""
    
    # Build conversation history
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": prompt})
    
    try:
        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=messages,
            temperature=0.7,
            max_tokens=1024
        )
        
        response_text = response.choices[0].message.content
        conversation_history.append({"role": "user", "content": prompt})
        conversation_history.append({"role": "assistant", "content": response_text})
        
        # Update emotion state based on response
        emotion_state = detect_emotion(response_text)
        
        return response_text
    except Exception as e:
        return f"I'm having trouble responding right now. Error: {str(e)}"

def listen_for_speech():
    """Listen for user speech with timeout handling"""
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        
        try:
            # Listen with 5-second timeout
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            print("Processing...")
            
            try:
                # Recognize speech using Google Web Speech API
                text = recognizer.recognize_google(audio)
                print(f"You said: {text}")
                return text
            except sr.UnknownValueError:
                print("Sorry, I didn't catch that.")
                return None
            except sr.RequestError as e:
                print(f"Recognition error: {e}")
                return None
                
        except sr.WaitTimeoutError:
            # Handle silence (5 seconds passed)
            current_time = time.time()
            if current_time - last_response_time > 5:
                return "[SILENCE]"
            return None

def main():
    global last_response_time, emotion_state
    
    speak("Hello! I'm your emotionally intelligent companion. How are you feeling today?")
    
    while True:
        user_input = listen_for_speech()
        
        if user_input == "[SILENCE]":
            # Handle silence after 5 seconds
            if emotion_state == "sad":
                response = "Hey... you went quiet there. Is everything okay? I'm here to listen."
            elif emotion_state == "angry":
                response = "I notice you've gone silent. Want to talk about what's frustrating you?"
            else:
                response = "You seem quiet. What's on your mind?"
            
            speak(response)
            last_response_time = time.time()
            
        elif user_input:
            # Process user input
            emotion_state = detect_emotion(user_input)
            response = get_groq_response(user_input)
            speak(response)
            last_response_time = time.time()

if __name__ == "__main__":
    main()