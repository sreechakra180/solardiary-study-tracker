# ===== SOLAR AI ASSISTANT SYSTEM =====
# A comprehensive AI assistant with voice interface, Google Drive integration, and leveling system

import speech_recognition as sr
import pyttsx3
import threading
import random
import json
import os
from datetime import datetime
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import time
import pickle

class GoogleDriveManager:
    """Manages Google Drive operations for SOLAR AI"""
    
    def __init__(self, credentials_file='credentials.json'):
        self.credentials_file = credentials_file
        self.service = None
        self.main_folder_id = None
        self.subfolders = {}
        
    def initialize_drive(self):
        """Initialize Google Drive API service"""
        try:
            creds = Credentials.from_service_account_file(self.credentials_file)
            self.service = build('drive', 'v3', credentials=creds)
            print("Google Drive service initialized successfully")
            return True
        except Exception as e:
            print(f"Failed to initialize Google Drive: {e}")
            return False
    
    def create_folder_structure(self):
        """Create main SOLAR_DATA folder and subfolders"""
        try:
            # Create main folder
            main_folder_metadata = {
                'name': 'SOLAR_DATA',
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            main_folder = self.service.files().create(
                body=main_folder_metadata,
                fields='id, name'
            ).execute()
            
            self.main_folder_id = main_folder['id']
            print(f"Created main folder: SOLAR_DATA (ID: {self.main_folder_id})")
            
            # Create subfolders
            subfolder_names = ['quad_degree', 'gate_prep', 'personal', 'diary', 'memory', 'system']
            
            for folder_name in subfolder_names:
                folder_metadata = {
                    'name': folder_name,
                    'parents': [self.main_folder_id],
                    'mimeType': 'application/vnd.google-apps.folder'
                }
                
                folder = self.service.files().create(
                    body=folder_metadata,
                    fields='id, name'
                ).execute()
                
                self.subfolders[folder_name] = folder['id']
                print(f"Created subfolder: {folder_name} (ID: {folder['id']})")
            
            return self.main_folder_id
            
        except HttpError as error:
            print(f"An error occurred while creating folders: {error}")
            return None
    
    def upload_file(self, folder_name, file_name, content, mime_type='text/plain'):
        """Upload a file to a specific subfolder"""
        try:
            if folder_name not in self.subfolders:
                print(f"Folder {folder_name} not found")
                return None
            
            file_metadata = {
                'name': file_name,
                'parents': [self.subfolders[folder_name]]
            }
            
            media_body = MediaIoBaseUpload(
                io.BytesIO(content.encode()),
                mimetype=mime_type,
                resumable=True
            )
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media_body,
                fields='id, name'
            ).execute()
            
            print(f"Uploaded file: {file_name} to {folder_name}")
            return file['id']
            
        except HttpError as error:
            print(f"An error occurred while uploading file: {error}")
            return None

class VoiceInterface:
    """Voice recognition and text-to-speech interface"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.engine = pyttsx3.init()
        self.listening = False
        self.wake_word = "SOLAR"
        
        # Configure voice settings
        self.engine.setProperty('rate', 175)
        self.engine.setProperty('volume', 0.9)
        
        # Get available voices
        voices = self.engine.getProperty('voices')
        if voices:
            # Try to use a female voice if available
            for voice in voices:
                if 'female' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
        
        # Calibrate microphone
        print("Calibrating microphone...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Microphone calibrated")
        
        # Configure recognition settings
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 4000
        self.recognizer.pause_threshold = 0.8
        self.recognizer.operation_timeout = None
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.8
    
    def start_listening(self):
        """Start continuous listening for wake word"""
        self.listening = True
        listening_thread = threading.Thread(target=self._continuous_listen, daemon=True)
        listening_thread.start()
        print("Voice interface started - listening for wake word 'SOLAR'")
    
    def stop_listening(self):
        """Stop continuous listening"""
        self.listening = False
        print("Voice interface stopped")
    
    def _continuous_listen(self):
        """Continuously listen for wake word"""
        while self.listening:
            try:
                with self.microphone as source:
                    # Listen with timeout to prevent blocking
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    
                    try:
                        transcript = self.recognizer.recognize_google(audio)
                        print(f"Heard: {transcript}")
                        
                        if self.wake_word.upper() in transcript.upper():
                            print("Wake word detected!")
                            self.respond("Yes? How can I assist you?")
                            # Process the command after wake word
                            self._process_command(transcript)
                            
                    except sr.UnknownValueError:
                        # Speech was unintelligible
                        continue
                    except sr.RequestError as e:
                        print(f"Could not request results from Google Speech Recognition service; {e}")
                        
            except sr.WaitTimeoutError:
                # Timeout occurred, continue listening
                continue
            except Exception as e:
                print(f"Error in continuous listening: {e}")
                time.sleep(1)
    
    def _process_command(self, transcript):
        """Process commands after wake word detection"""
        # Remove wake word from transcript
        command = transcript.upper().replace(self.wake_word.upper(), "").strip()
        
        # Basic command processing
        if "STATUS" in command:
            status = solar_system.leveling.get_status()
            self.respond(f"Current status: {status}")
        elif "LEVEL" in command:
            level = solar_system.leveling.level
            self.respond(f"Current level: {level}")
        elif "XP" in command:
            xp = solar_system.leveling.xp
            self.respond(f"Current experience points: {xp}")
        elif "HELP" in command:
            self.respond("Available commands: status, level, XP, help, stop")
        elif "STOP" in command or "EXIT" in command:
            self.respond("Goodbye!")
            solar_system.shutdown()
        else:
            # Add XP for trying to interact
            solar_system.leveling.add_xp(5, "Voice interaction attempt")
            self.respond("I heard you, but I'm not sure what you want. Try saying help for available commands.")
    
    def respond(self, text):
        """Convert text to speech and play it"""
        try:
            print(f"SOLAR: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
    
    def listen_once(self, prompt="Listening..."):
        """Listen for a single command"""
        self.respond(prompt)
        
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                transcript = self.recognizer.recognize_google(audio)
                print(f"Heard: {transcript}")
                return transcript
            except sr.WaitTimeoutError:
                self.respond("I didn't hear anything.")
                return None
            except sr.UnknownValueError:
                self.respond("I couldn't understand what you said.")
                return None
            except sr.RequestError as e:
                self.respond("I'm having trouble connecting to the speech service.")
                return None

class LevelingSystem:
    """Experience and leveling system for SOLAR AI"""
    
    def __init__(self, save_file='solar_leveling.dat'):
        self.save_file = save_file
        self.level = 1
        self.xp = 0
        self.abilities = []
        self.xp_history = []
        self.total_xp = 0
        self.load_state()
    
    def add_xp(self, amount, reason=""):
        """Add experience points and check for level up"""
        self.xp += amount
        self.total_xp += amount
        self.xp_history.append({
            'amount': amount,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        })
        
        print(f"Gained {amount} XP for: {reason}")
        
        # Check for level up
        xp_needed = self.level * 100
        if self.xp >= xp_needed:
            self.level_up()
        
        self.save_state()
    
    def level_up(self):
        """Handle level up mechanics"""
        self.level += 1
        self.xp = 0  # Reset XP for new level
        
        # Unlock new abilities
        new_ability = self.unlock_ability()
        
        # Celebrate level up
        self.celebrate(new_ability)
        
        self.save_state()
    
    def unlock_ability(self):
        """Unlock abilities based on level"""
        abilities = {
            3: "Voice Diary Compilation",
            5: "Predictive Scheduling", 
            10: "Cross-Degree Optimization",
            15: "Autonomous Research Assistant",
            20: "Advanced Memory Management",
            25: "Multi-Domain Synthesis",
            30: "Predictive Analysis Engine"
        }
        
        if self.level in abilities:
            ability = abilities[self.level]
            self.abilities.append(ability)
            return ability
        return None
    
    def celebrate(self, new_ability=None):
        """Celebrate level up with voice messages"""
        messages = [
            f"LEVEL UP! Now level {self.level}!",
            f"Power surge detected! Level {self.level} achieved!",
            f"Evolution complete! Welcome to level {self.level}!",
            f"Systems upgraded! Level {self.level} unlocked!",
            f"Growth detected! Advanced to level {self.level}!"
        ]
        
        celebration_message = random.choice(messages)
        
        if new_ability:
            celebration_message += f" New ability unlocked: {new_ability}!"
        
        if hasattr(solar_system, 'voice'):
            solar_system.voice.respond(celebration_message)
        else:
            print(celebration_message)
    
    def get_status(self):
        """Get current level status"""
        xp_needed = self.level * 100
        xp_progress = self.xp
        return f"[Level {self.level} | {xp_progress}/{xp_needed} XP | Total: {self.total_xp} XP]"
    
    def get_abilities(self):
        """Get list of unlocked abilities"""
        return self.abilities.copy()
    
    def save_state(self):
        """Save leveling state to file"""
        try:
            state = {
                'level': self.level,
                'xp': self.xp,
                'total_xp': self.total_xp,
                'abilities': self.abilities,
                'xp_history': self.xp_history[-100:]  # Keep last 100 entries
            }
            
            with open(self.save_file, 'wb') as f:
                pickle.dump(state, f)
                
        except Exception as e:
            print(f"Error saving leveling state: {e}")
    
    def load_state(self):
        """Load leveling state from file"""
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'rb') as f:
                    state = pickle.load(f)
                    
                self.level = state.get('level', 1)
                self.xp = state.get('xp', 0)
                self.total_xp = state.get('total_xp', 0)
                self.abilities = state.get('abilities', [])
                self.xp_history = state.get('xp_history', [])
                
                print(f"Loaded leveling state: {self.get_status()}")
            else:
                print("No previous leveling state found. Starting fresh.")
                
        except Exception as e:
            print(f"Error loading leveling state: {e}")
            print("Starting with fresh leveling state")

class SOLARAI:
    """Main SOLAR AI System"""
    
    def __init__(self):
        print("Initializing SOLAR AI System...")
        
        # Initialize components
        self.drive = GoogleDriveManager()
        self.voice = VoiceInterface()
        self.leveling = LevelingSystem()
        
        # System state
        self.running = False
        self.start_time = datetime.now()
        
        # Initialize Google Drive
        print("Setting up Google Drive integration...")
        if self.drive.initialize_drive():
            folder_id = self.drive.create_folder_structure()
            if folder_id:
                print("Google Drive folder structure created successfully")
            else:
                print("Warning: Could not create Google Drive folder structure")
        else:
            print("Warning: Google Drive integration failed")
        
        print("SOLAR AI System initialization complete")
    
    def start(self):
        """Start the SOLAR AI system"""
        self.running = True
        
        # Start voice interface
        self.voice.start_listening()
        
        # Welcome message
        status = self.leveling.get_status()
        welcome_messages = [
            f"SOLAR online. {status} Systems ready. How can I assist today?",
            f"SOLAR activated. {status} All systems operational. Awaiting your command.",
            f"SOLAR initialized. {status} Ready to serve. What would you like to do?"
        ]
        
        welcome_message = random.choice(welcome_messages)
        self.voice.respond(welcome_message)
        
        # Add XP for system startup
        self.leveling.add_xp(10, "System startup")
        
        print("SOLAR AI is now running. Say 'SOLAR' followed by a command to interact.")
        print("Available commands: status, level, XP, help, stop")
        
        try:
            # Keep the system running
            while self.running:
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\nShutdown signal received")
            self.shutdown()
    
    def shutdown(self):
        """Shutdown the SOLAR AI system"""
        print("Shutting down SOLAR AI System...")
        
        # Stop voice interface
        self.voice.stop_listening()
        
        # Save final state
        self.leveling.save_state()
        
        # Goodbye message
        uptime = datetime.now() - self.start_time
        self.voice.respond(f"SOLAR shutting down. Session duration: {uptime}. Goodbye!")
        
        self.running = False
        print("SOLAR AI System shutdown complete")

# ===== MAIN EXECUTION =====
if __name__ == "__main__":
    try:
        # Create and start SOLAR AI
        solar_system = SOLARAI()
        solar_system.start()
        
    except Exception as e:
        print(f"Fatal error: {e}")
        if 'solar_system' in locals():
            solar_system.shutdown()