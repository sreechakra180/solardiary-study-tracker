# ===== SOLAR AI ASSISTANT SYSTEM - ENHANCED VERSION =====
# Voice-first AI assistant with Solo Leveling mechanics
# Designed for O. Sree Chakra Reddy - Financial independence by 25

import speech_recognition as sr
import pyttsx3
import threading
import json
import os
import time
import pickle
import pytz
from datetime import datetime, timedelta
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import schedule
import io
from googleapiclient.http import MediaIoBaseUpload
import random

class UserProfile:
    """User profile management for O. Sree Chakra Reddy"""
    
    def __init__(self):
        self.name = "O. Sree Chakra Reddy"
        self.age = 19
        self.goal = "Financial independence by 25"
        self.created_at = datetime.now(pytz.timezone('Asia/Kolkata'))
        self.last_daily_reset = self.created_at.date()
        self.total_study_hours = {
            'quad_degree': 0,
            'gate_prep': 0,
            'exercise': 0,
            'tasks_completed': 0
        }
        self.daily_stats = {
            'quad_degree_hours': 0,
            'gate_prep_hours': 0,
            'exercise_hours': 0,
            'tasks_completed': 0,
            'xp_earned_today': 0
        }
        
    def get_progress_summary(self):
        """Get user progress summary"""
        years_to_goal = 25 - self.age
        return f"{self.name}, Age {self.age}, {years_to_goal} years to {self.goal}"
    
    def reset_daily_stats(self):
        """Reset daily statistics"""
        self.daily_stats = {
            'quad_degree_hours': 0,
            'gate_prep_hours': 0,
            'exercise_hours': 0,
            'tasks_completed': 0,
            'xp_earned_today': 0
        }
        self.last_daily_reset = datetime.now(pytz.timezone('Asia/Kolkata')).date()

class EnhancedLevelingSystem:
    """Enhanced leveling system with Solo Leveling mechanics"""
    
    def __init__(self, user_profile):
        self.user_profile = user_profile
        self.level = 1
        self.xp = 0
        self.total_xp = 0
        self.abilities = []
        self.xp_history = []
        self.last_daily_reset = datetime.now(pytz.timezone('Asia/Kolkata')).date()
        
        # Level thresholds based on level ranges
        self.level_thresholds = {
            (1, 5): 100,    # Levels 1-5: 100 XP per level
            (6, 10): 150,   # Levels 6-10: 150 XP per level  
            (11, 20): 200   # Levels 11-20: 200 XP per level
        }
        
        # XP rates for different activities
        self.xp_rates = {
            'quad_degree': 10,    # 10 XP per hour
            'gate_prep': 15,    # 15 XP per hour
            'exercise': 8,       # 8 XP per hour
            'task': 5            # 5 XP per task
        }
        
        self.load_state()
    
    def get_xp_needed_for_level(self, level):
        """Get XP needed for specific level based on level ranges"""
        for (min_level, max_level), xp_needed in self.level_thresholds.items():
            if min_level <= level <= max_level:
                return xp_needed
        return 200  # Default for levels above 20
    
    def add_xp(self, amount, activity_type="", duration_hours=0, task_count=0):
        """Add XP with detailed tracking"""
        self.xp += amount
        self.total_xp += amount
        self.user_profile.daily_stats['xp_earned_today'] += amount
        
        # Track XP history
        xp_entry = {
            'amount': amount,
            'activity_type': activity_type,
            'duration_hours': duration_hours,
            'task_count': task_count,
            'timestamp': datetime.now(pytz.timezone('Asia/Kolkata')).isoformat(),
            'level_before': self.level,
            'xp_before': self.xp - amount
        }
        self.xp_history.append(xp_entry)
        
        print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] +{amount} XP for {activity_type}")
        
        # Check for level up
        xp_needed = self.get_xp_needed_for_level(self.level)
        if self.xp >= xp_needed:
            self.level_up()
        
        self.save_state()
    
    def add_quad_degree_time(self, hours):
        """Add quad degree study time and XP"""
        xp_gained = hours * self.xp_rates['quad_degree']
        self.user_profile.daily_stats['quad_degree_hours'] += hours
        self.user_profile.total_study_hours['quad_degree'] += hours
        self.add_xp(xp_gained, "Quad Degree Study", hours)
    
    def add_gate_prep_time(self, hours):
        """Add GATE preparation time and XP"""
        xp_gained = hours * self.xp_rates['gate_prep']
        self.user_profile.daily_stats['gate_prep_hours'] += hours
        self.user_profile.total_study_hours['gate_prep'] += hours
        self.add_xp(xp_gained, "GATE Preparation", hours)
    
    def add_exercise_time(self, hours):
        """Add exercise time and XP"""
        xp_gained = hours * self.xp_rates['exercise']
        self.user_profile.daily_stats['exercise_hours'] += hours
        self.user_profile.total_study_hours['exercise'] += hours
        self.add_xp(xp_gained, "Exercise", hours)
    
    def complete_tasks(self, task_count):
        """Complete tasks and earn XP"""
        xp_gained = task_count * self.xp_rates['task']
        self.user_profile.daily_stats['tasks_completed'] += task_count
        self.user_profile.total_study_hours['tasks_completed'] += task_count
        self.add_xp(xp_gained, "Task Completion", 0, task_count)
    
    def level_up(self):
        """Handle level up with enhanced mechanics"""
        old_level = self.level
        self.level += 1
        self.xp = 0  # Reset XP for new level
        
        # Unlock new abilities
        new_ability = self.unlock_ability()
        
        # Celebrate level up
        self.celebrate(new_ability)
        
        self.save_state()
    
    def unlock_ability(self):
        """Unlock abilities based on level with Solo Leveling theme"""
        abilities = {
            2: "Enhanced Focus",
            3: "Voice Diary Compilation",
            5: "Predictive Scheduling",
            7: "Memory Palace",
            10: "Cross-Degree Optimization",
            12: "Time Dilation Study",
            15: "Autonomous Research Assistant",
            18: "Quantum Learning",
            20: "Ascended Intellect"
        }
        
        if self.level in abilities:
            ability = abilities[self.level]
            self.abilities.append(ability)
            return ability
        return None
    
    def celebrate(self, new_ability=None):
        """Celebrate level up with Solo Leveling style messages"""
        messages = [
            f"[Lvl.{self.level} | 0/{self.get_xp_needed_for_level(self.level)} XP] LEVEL UP! Welcome to level {self.level}!",
            f"[Lvl.{self.level} | 0/{self.get_xp_needed_for_level(self.level)} XP] Power surge detected! Level {self.level} achieved!",
            f"[Lvl.{self.level} | 0/{self.get_xp_needed_for_level(self.level)} XP] Evolution complete! Advanced to level {self.level}!",
            f"[Lvl.{self.level} | 0/{self.get_xp_needed_for_level(self.level)} XP] Systems upgraded! Level {self.level} unlocked!"
        ]
        
        celebration_message = random.choice(messages)
        
        if new_ability:
            celebration_message += f" New ability unlocked: {new_ability}!"
        
        return celebration_message
    
    def get_status(self):
        """Get current level status with Solo Leveling format"""
        xp_needed = self.get_xp_needed_for_level(self.level)
        return f"[Lvl.{self.level} | {self.xp}/{xp_needed} XP]"
    
    def check_daily_reset(self):
        """Check if daily reset is needed"""
        current_date = datetime.now(pytz.timezone('Asia/Kolkata')).date()
        if current_date > self.last_daily_reset:
            self.perform_daily_reset()
    
    def perform_daily_reset(self):
        """Perform daily reset at 00:00 IST"""
        print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] Daily reset initiated...")
        
        # Reset daily stats
        self.user_profile.reset_daily_stats()
        self.last_daily_reset = datetime.now(pytz.timezone('Asia/Kolkata')).date()
        
        # Award bonus XP for consistent daily activity
        if self.user_profile.daily_stats['xp_earned_today'] > 0:
            bonus_xp = 25
            self.add_xp(bonus_xp, "Daily Activity Bonus")
        
        self.save_state()
        print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] Daily reset complete!")
    
    def save_state(self):
        """Save leveling state to file"""
        try:
            state = {
                'level': self.level,
                'xp': self.xp,
                'total_xp': self.total_xp,
                'abilities': self.abilities,
                'xp_history': self.xp_history[-100:],  # Keep last 100 entries
                'last_daily_reset': self.last_daily_reset.isoformat(),
                'user_profile': {
                    'total_study_hours': self.user_profile.total_study_hours,
                    'daily_stats': self.user_profile.daily_stats,
                    'last_daily_reset': self.user_profile.last_daily_reset.isoformat()
                }
            }
            
            with open('solar_leveling.dat', 'wb') as f:
                pickle.dump(state, f)
                
        except Exception as e:
            print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] Error saving leveling state: {e}")
    
    def load_state(self):
        """Load leveling state from file"""
        try:
            if os.path.exists('solar_leveling.dat'):
                with open('solar_leveling.dat', 'rb') as f:
                    state = pickle.load(f)
                    
                self.level = state.get('level', 1)
                self.xp = state.get('xp', 0)
                self.total_xp = state.get('total_xp', 0)
                self.abilities = state.get('abilities', [])
                self.xp_history = state.get('xp_history', [])
                self.last_daily_reset = datetime.fromisoformat(state.get('last_daily_reset', datetime.now().date().isoformat())).date()
                
                # Load user profile data
                user_data = state.get('user_profile', {})
                if user_data:
                    self.user_profile.total_study_hours = user_data.get('total_study_hours', self.user_profile.total_study_hours)
                    self.user_profile.daily_stats = user_data.get('daily_stats', self.user_profile.daily_stats)
                    if 'last_daily_reset' in user_data:
                        self.user_profile.last_daily_reset = datetime.fromisoformat(user_data['last_daily_reset']).date()
                
                print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] Loaded leveling state")
            else:
                print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] No previous leveling state found. Starting fresh.")
                
        except Exception as e:
            print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] Error loading leveling state: {e}")
            print(f"[Lvl.{self.level} | {self.xp}/{self.get_xp_needed_for_level(self.level)} XP] Starting with fresh leveling state")

class EnhancedVoiceInterface:
    """Enhanced voice interface with Solo Leveling themed responses"""
    
    def __init__(self, leveling_system):
        self.leveling = leveling_system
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
        print(f"{self.leveling.get_status()} Calibrating microphone...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        print(f"{self.leveling.get_status()} Microphone calibrated")
        
        # Configure recognition settings
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 4000
        self.recognizer.pause_threshold = 0.8
        self.recognizer.operation_timeout = None
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.8
    
    def respond(self, text):
        """Convert text to speech with Solo Leveling prefix"""
        try:
            # Add level/XP prefix to all responses
            prefix = self.leveling.get_status()
            full_response = f"{prefix} {text}"
            print(f"SOLAR: {full_response}")
            self.engine.say(full_response)
            self.engine.runAndWait()
        except Exception as e:
            print(f"{self.leveling.get_status()} Error in text-to-speech: {e}")
    
    def start_listening(self):
        """Start continuous listening for wake word"""
        self.listening = True
        listening_thread = threading.Thread(target=self._continuous_listen, daemon=True)
        listening_thread.start()
        self.respond("Voice interface activated. Listening for wake word 'SOLAR'")
    
    def stop_listening(self):
        """Stop continuous listening"""
        self.listening = False
        self.respond("Voice interface deactivated")
    
    def _continuous_listen(self):
        """Continuously listen for wake word"""
        while self.listening:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    
                    try:
                        transcript = self.recognizer.recognize_google(audio)
                        print(f"{self.leveling.get_status()} Heard: {transcript}")
                        
                        if self.wake_word.upper() in transcript.upper():
                            self.respond("Yes? How can I assist you today?")
                            self._process_command(transcript)
                            
                    except sr.UnknownValueError:
                        continue
                    except sr.RequestError as e:
                        print(f"{self.leveling.get_status()} Speech recognition error: {e}")
                        
            except sr.WaitTimeoutError:
                continue
            except Exception as e:
                print(f"{self.leveling.get_status()} Error in continuous listening: {e}")
                time.sleep(1)
    
    def _process_command(self, transcript):
        """Process commands after wake word detection"""
        command = transcript.upper().replace(self.wake_word.upper(), "").strip()
        
        # Basic commands
        if "STATUS" in command:
            status = self.leveling.get_status()
            user_progress = self.leveling.user_profile.get_progress_summary()
            self.respond(f"System status: {status}. {user_progress}")
            
        elif "LEVEL" in command:
            level = self.leveling.level
            xp_needed = self.leveling.get_xp_needed_for_level(level)
            self.respond(f"Current level: {level}. XP needed for next level: {xp_needed}")
            
        elif "XP" in command:
            xp = self.leveling.xp
            total_xp = self.leveling.total_xp
            self.respond(f"Current XP: {xp}. Total XP earned: {total_xp}")
            
        elif "STUDY" in command:
            self.respond("Study modes available: quad degree, gate prep, exercise, tasks")
            
        elif "QUAD" in command:
            self.respond("Starting quad degree study session. How many hours?")
            # In a real implementation, you'd parse the hours from the response
            
        elif "GATE" in command:
            self.respond("Starting GATE preparation session. How many hours?")
            
        elif "EXERCISE" in command:
            self.respond("Starting exercise session. How many hours?")
            
        elif "TASKS" in command:
            self.respond("Task completion mode. How many tasks completed?")
            
        elif "HELP" in command:
            self.respond("Available commands: status, level, XP, study, quad, gate, exercise, tasks, help, stop")
            
        elif "STOP" in command or "EXIT" in command:
            self.respond("Shutting down systems. Goodbye!")
            # Signal shutdown
            
        else:
            # Add XP for trying to interact
            self.leveling.add_xp(2, "Voice interaction attempt")
            self.respond("Command recognized. I'm learning to better assist you.")

class EnhancedGoogleDriveManager:
    """Enhanced Google Drive manager with auto-sync capabilities"""
    
    def __init__(self, credentials_file='credentials.json'):
        self.credentials_file = credentials_file
        self.service = None
        self.main_folder_id = None
        self.subfolders = {}
        self.last_sync = None
        self.sync_interval = 15  # minutes
        
    def initialize_drive(self):
        """Initialize Google Drive API service"""
        try:
            creds = Credentials.from_service_account_file(self.credentials_file)
            self.service = build('drive', 'v3', credentials=creds)
            print("[SYSTEM] Google Drive service initialized successfully")
            return True
        except Exception as e:
            print(f"[SYSTEM] Failed to initialize Google Drive: {e}")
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
            print(f"[SYSTEM] Created main folder: SOLAR_DATA (ID: {self.main_folder_id})")
            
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
                print(f"[SYSTEM] Created subfolder: {folder_name} (ID: {folder['id']})")
            
            return self.main_folder_id
            
        except HttpError as error:
            print(f"[SYSTEM] Error creating folders: {error}")
            return None
    
    def sync_data(self, leveling_system):
        """Sync data to Google Drive every 15 minutes"""
        try:
            current_time = datetime.now()
            if self.last_sync is None or (current_time - self.last_sync).total_seconds() >= self.sync_interval * 60:
                
                print(f"{leveling_system.get_status()} Initiating auto-sync to Google Drive...")
                
                # Create sync data
                sync_data = {
                    'timestamp': current_time.isoformat(),
                    'level': leveling_system.level,
                    'xp': leveling_system.xp,
                    'total_xp': leveling_system.total_xp,
                    'daily_stats': leveling_system.user_profile.daily_stats,
                    'total_study_hours': leveling_system.user_profile.total_study_hours
                }
                
                # Upload to system folder
                self.upload_file('system', f'sync_{current_time.strftime("%Y%m%d_%H%M%S")}.json', 
                               json.dumps(sync_data, indent=2), 'application/json')
                
                self.last_sync = current_time
                print(f"{leveling_system.get_status()} Auto-sync completed successfully")
                
        except Exception as e:
            print(f"{leveling_system.get_status()} Auto-sync failed: {e}")
    
    def upload_file(self, folder_name, file_name, content, mime_type='text/plain'):
        """Upload a file to a specific subfolder"""
        try:
            if folder_name not in self.subfolders:
                print(f"[SYSTEM] Folder {folder_name} not found")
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
            
            print(f"[SYSTEM] Uploaded file: {file_name} to {folder_name}")
            return file['id']
            
        except HttpError as error:
            print(f"[SYSTEM] Error uploading file: {error}")
            return None

class EnhancedSOLARAI:
    """Enhanced SOLAR AI System with Solo Leveling mechanics"""
    
    def __init__(self):
        print("[SYSTEM] Initializing Enhanced SOLAR AI System...")
        
        # Initialize user profile
        self.user_profile = UserProfile()
        print(f"[SYSTEM] User profile loaded: {self.user_profile.get_progress_summary()}")
        
        # Initialize components
        self.leveling = EnhancedLevelingSystem(self.user_profile)
        self.voice = EnhancedVoiceInterface(self.leveling)
        self.drive = EnhancedGoogleDriveManager()
        
        # System state
        self.running = False
        self.start_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        
        # Initialize Google Drive
        print("[SYSTEM] Setting up Google Drive integration...")
        if self.drive.initialize_drive():
            folder_id = self.drive.create_folder_structure()
            if folder_id:
                print("[SYSTEM] Google Drive folder structure created successfully")
            else:
                print("[WARNING] Could not create Google Drive folder structure")
        else:
            print("[WARNING] Google Drive integration failed")
        
        # Schedule daily reset at 00:00 IST
        self.schedule_daily_reset()
        
        # Schedule auto-sync every 15 minutes
        self.schedule_auto_sync()
        
        print("[SYSTEM] Enhanced SOLAR AI System initialization complete")
    
    def schedule_daily_reset(self):
        """Schedule daily reset at 00:00 IST"""
        ist_timezone = pytz.timezone('Asia/Kolkata')
        
        def daily_reset_job():
            self.leveling.perform_daily_reset()
        
        schedule.every().day.at("00:00").do(daily_reset_job)
        print("[SYSTEM] Daily reset scheduled for 00:00 IST")
    
    def schedule_auto_sync(self):
        """Schedule auto-sync every 15 minutes"""
        def auto_sync_job():
            self.drive.sync_data(self.leveling)
        
        schedule.every(15).minutes.do(auto_sync_job)
        print("[SYSTEM] Auto-sync scheduled every 15 minutes")
    
    def perform_initialization_sequence(self):
        """Perform initialization sequence with Solo Leveling theme"""
        print("[SYSTEM] Beginning initialization sequence...")
        
        # Check for daily reset on startup
        self.leveling.check_daily_reset()
        
        # Welcome messages with Solo Leveling theme
        welcome_messages = [
            f"{self.leveling.get_status()} SOLAR system initializing...",
            f"{self.leveling.get_status()} Loading user profile: {self.user_profile.name}",
            f"{self.leveling.get_status()} Goal detected: {self.user_profile.goal}",
            f"{self.leveling.get_status()} {6 - self.user_profile.age} years remaining to achieve financial independence",
            f"{self.leveling.get_status()} Systems online. Ready to begin your journey to level 20+",
            f"{self.leveling.get_status()} Welcome back, Hunter. Your path to financial freedom continues..."
        ]
        
        for message in welcome_messages:
            print(message)
            time.sleep(1)
        
        # Add XP for system startup
        self.leveling.add_xp(15, "System initialization")
        
        # Final welcome with current status
        final_welcome = f"{self.leveling.get_status()} SOLAR AI ready. {self.user_profile.get_progress_summary()}. Say 'SOLAR' to begin your journey!"
        self.voice.respond(final_welcome)
    
    def start(self):
        """Start the Enhanced SOLAR AI system"""
        self.running = True
        
        # Perform initialization sequence
        self.perform_initialization_sequence()
        
        # Start voice interface
        self.voice.start_listening()
        
        print("[SYSTEM] Enhanced SOLAR AI is now running")
        print("[SYSTEM] Available voice commands: status, level, XP, study, quad, gate, exercise, tasks, help, stop")
        print("[SYSTEM] Daily reset scheduled for 00:00 IST")
        print("[SYSTEM] Auto-sync scheduled every 15 minutes")
        
        try:
            # Main loop with scheduling
            while self.running:
                schedule.run_pending()
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n[SYSTEM] Shutdown signal received")
            self.shutdown()
    
    def shutdown(self):
        """Shutdown the Enhanced SOLAR AI system"""
        print("[SYSTEM] Initiating shutdown sequence...")
        
        # Final sync before shutdown
        self.drive.sync_data(self.leveling)
        
        # Stop voice interface
        self.voice.stop_listening()
        
        # Save final state
        self.leveling.save_state()
        
        # Calculate session duration
        session_duration = datetime.now(pytz.timezone('Asia/Kolkata')) - self.start_time
        
        # Shutdown message
        shutdown_message = f"{self.leveling.get_status()} SOLAR shutting down. Session duration: {session_duration}. Total progress: {self.leveling.total_xp} XP earned. Keep striving for financial independence!"
        self.voice.respond(shutdown_message)
        
        self.running = False
        print("[SYSTEM] Enhanced SOLAR AI System shutdown complete")

# ===== MAIN EXECUTION =====
if __name__ == "__main__":
    try:
        # Create and start Enhanced SOLAR AI
        solar_system = EnhancedSOLARAI()
        solar_system.start()
        
    except Exception as e:
        print(f"[FATAL ERROR] {e}")
        if 'solar_system' in locals():
            solar_system.shutdown()