# ===== SOLAR AI WITH COMPREHENSIVE TRACKING SYSTEMS =====
# Advanced AI assistant with quad-degree and GATE preparation tracking

import os
import json
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import speech_recognition as sr
import pyttsx3
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pytz

# Import tracking systems
from tracking_systems import (
    TrackingSystem, VoiceCommandProcessor, VoiceResponseTemplates,
    DegreeProgram, GateSubject, WeeklyReport
)

class EnhancedUserProfile:
    """Enhanced user profile with tracking integration"""
    
    def __init__(self):
        self.profile_file = "user_profile.json"
        self.data = self.load_profile()
        self.xp_calculator = XPCalculator()
    
    def load_profile(self) -> Dict:
        """Load user profile from file"""
        if os.path.exists(self.profile_file):
            try:
                with open(self.profile_file, 'r') as f:
                    return json.load(f)
            except:
                return self.create_default_profile()
        return self.create_default_profile()
    
    def create_default_profile(self) -> Dict:
        """Create default user profile"""
        return {
            "name": "User",
            "level": 1,
            "xp": 0,
            "xp_to_next_level": 100,
            "total_study_hours": 0,
            "gate_hours_today": 0,
            "last_gate_reset": datetime.now().isoformat(),
            "achievements": [],
            "daily_goals": {
                "gate_hours": 5,
                "study_hours": 8
            },
            "programs": [
                "IIT Madras Data Science",
                "RGUKT ECE",
                "RGUKT AI",
                "RGUKT ML", 
                "RGUKT Quantum"
            ]
        }
    
    def save_profile(self):
        """Save user profile to file"""
        with open(self.profile_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def add_xp(self, xp_amount: int) -> Tuple[bool, int]:
        """Add XP and handle level ups"""
        self.data["xp"] += xp_amount
        leveled_up = False
        
        while self.data["xp"] >= self.data["xp_to_next_level"]:
            self.data["xp"] -= self.data["xp_to_next_level"]
            self.data["level"] += 1
            self.data["xp_to_next_level"] = self.calculate_xp_for_level(self.data["level"] + 1)
            leveled_up = True
        
        self.save_profile()
        return leveled_up, self.data["level"]
    
    def calculate_xp_for_level(self, level: int) -> int:
        """Calculate XP required for a level"""
        return 100 + (level - 1) * 50
    
    def check_daily_reset(self):
        """Check if daily goals need to be reset"""
        last_reset = datetime.fromisoformat(self.data["last_gate_reset"])
        if datetime.now() - last_reset >= timedelta(days=1):
            self.data["gate_hours_today"] = 0
            self.data["last_gate_reset"] = datetime.now().isoformat()
            self.save_profile()
    
    def update_study_hours(self, hours: float):
        """Update total study hours"""
        self.data["total_study_hours"] += hours
        self.save_profile()
    
    def add_achievement(self, achievement: str):
        """Add achievement to profile"""
        if achievement not in self.data["achievements"]:
            self.data["achievements"].append(achievement)
            self.save_profile()

class XPCalculator:
    """XP calculation for various activities"""
    
    def calculate_study_xp(self, program: str, duration_minutes: int, session_type: str) -> int:
        """Calculate XP for study sessions"""
        base_xp = duration_minutes // 10
        
        type_multipliers = {
            "Study": 1.0,
            "Assignment": 1.2,
            "Exam": 1.5,
            "Revision": 1.1,
            "Mock Test": 1.3
        }
        
        multiplier = type_multipliers.get(session_type, 1.0)
        total_xp = int(base_xp * multiplier)
        
        # Bonus for longer sessions
        if duration_minutes >= 120:
            total_xp += 10
        elif duration_minutes >= 60:
            total_xp += 5
        
        return total_xp
    
    def calculate_gate_xp(self, duration_minutes: int, accuracy: float, questions_attempted: int) -> int:
        """Calculate XP for GATE sessions"""
        base_xp = duration_minutes // 15
        
        # Accuracy bonus
        accuracy_bonus = 0
        if accuracy >= 85:
            accuracy_bonus = 20
        elif accuracy >= 70:
            accuracy_bonus = 15
        elif accuracy >= 55:
            accuracy_bonus = 10
        elif accuracy >= 40:
            accuracy_bonus = 5
        
        # Questions bonus
        questions_bonus = questions_attempted // 10
        
        return base_xp + accuracy_bonus + questions_bonus

class EnhancedVoiceInterface:
    """Enhanced voice interface with tracking integration"""
    
    def __init__(self, user_profile: EnhancedUserProfile, tracking_system: TrackingSystem):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.user_profile = user_profile
        self.tracking_system = tracking_system
        self.voice_processor = VoiceCommandProcessor(tracking_system)
        self.voice_templates = VoiceResponseTemplates()
        self.wake_word = "solar"
        self.is_listening = False
        self.setup_voice_properties()
    
    def setup_voice_properties(self):
        """Setup voice properties"""
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)
        self.engine.setProperty('rate', 180)
        self.engine.setProperty('volume', 0.9)
    
    def speak(self, text: str):
        """Speak text with level and XP prefix"""
        level = self.user_profile.data["level"]
        xp = self.user_profile.data["xp"]
        full_text = f"Level {level} - {xp} XP: {text}"
        print(f"SOLAR: {full_text}")
        self.engine.say(full_text)
        self.engine.runAndWait()
    
    def listen_for_wake_word(self) -> bool:
        """Listen for wake word"""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening for wake word...")
                audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=2)
                
                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    if self.wake_word in text:
                        print(f"Wake word detected: {text}")
                        return True
                except sr.UnknownValueError:
                    pass
                except sr.RequestError:
                    pass
        except sr.WaitTimeoutError:
            pass
        
        return False
    
    def listen_for_command(self, timeout: int = 5) -> Optional[str]:
        """Listen for voice command"""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening for command...")
                self.speak("I'm listening")
                
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=5)
                
                try:
                    text = self.recognizer.recognize_google(audio)
                    print(f"Heard: {text}")
                    return text
                except sr.UnknownValueError:
                    self.speak("I didn't understand that")
                    return None
                except sr.RequestError:
                    self.speak("I'm having trouble connecting to the speech service")
                    return None
        except sr.WaitTimeoutError:
            self.speak("I didn't hear anything")
            return None
    
    def process_voice_command(self, command: str) -> str:
        """Process voice command and return response"""
        response_type, result = self.voice_processor.process_command(command)
        
        if response_type == "study_session" and result:
            success, message, xp_earned = result
            if success:
                leveled_up, new_level = self.user_profile.add_xp(xp_earned)
                if leveled_up:
                    self.speak(f"Congratulations! You've reached level {new_level}!")
                return message
            else:
                return f"Error: {message}"
        
        elif response_type == "gate_start" and result:
            success, message, _ = result
            return message
        
        elif response_type == "gate_end" and result:
            success, message, xp_earned = result
            if success:
                leveled_up, new_level = self.user_profile.add_xp(xp_earned)
                if leveled_up:
                    self.speak(f"Congratulations! You've reached level {new_level}!")
            return message
        
        elif response_type == "progress" and result:
            success, message, _ = result
            return message
        
        elif response_type == "weekly_report" and result:
            success, message, _ = result
            return message
        
        elif response_type == "error":
            return result[1] if result else "Error processing command"
        
        return "I didn't understand that command. Try saying 'log 2 hours Quantum' or 'start GATE session'"

class EnhancedGoogleDriveManager:
    """Enhanced Google Drive manager with tracking data sync"""
    
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/drive.file']
        self.service = None
        self.tracking_folder_id = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Google Drive"""
        creds = None
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('drive', 'v3', credentials=creds)
        self.setup_tracking_folder()
    
    def setup_tracking_folder(self):
        """Setup main tracking folder"""
        try:
            folder_name = "SOLAR_AI_Tracking_Data"
            
            # Check if folder exists
            results = self.service.files().list(
                q=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder'",
                fields="files(id, name)"
            ).execute()
            
            if results.get('files'):
                self.tracking_folder_id = results['files'][0]['id']
            else:
                # Create folder
                file_metadata = {
                    'name': folder_name,
                    'mimeType': 'application/vnd.google-apps.folder'
                }
                
                file = self.service.files().create(body=file_metadata, fields='id').execute()
                self.tracking_folder_id = file.get('id')
                
                # Create subfolders
                subfolders = ['Study_Sessions', 'Assignments', 'Exams', 'GATE_Sessions', 'Weekly_Reports']
                for subfolder in subfolders:
                    subfolder_metadata = {
                        'name': subfolder,
                        'mimeType': 'application/vnd.google-apps.folder',
                        'parents': [self.tracking_folder_id]
                    }
                    self.service.files().create(body=subfolder_metadata, fields='id').execute()
            
        except Exception as e:
            print(f"Error setting up Google Drive: {e}")
    
    def upload_tracking_data(self, file_name: str, file_content: str, folder_name: str):
        """Upload tracking data to Google Drive"""
        try:
            if not self.tracking_folder_id:
                return False
            
            # Get subfolder ID
            results = self.service.files().list(
                q=f"name='{folder_name}' and '{self.tracking_folder_id}' in parents",
                fields="files(id, name)"
            ).execute()
            
            if not results.get('files'):
                return False
            
            folder_id = results['files'][0]['id']
            
            # Create file
            file_metadata = {
                'name': file_name,
                'parents': [folder_id]
            }
            
            from io import BytesIO
            media = BytesIO(file_content.encode())
            
            self.service.files().create(
                body=file_metadata,
                media_body=BytesIO(file_content.encode()),
                fields='id'
            ).execute()
            
            return True
            
        except Exception as e:
            print(f"Error uploading to Google Drive: {e}")
            return False

class EnhancedSOLARAI:
    """Enhanced SOLAR AI with comprehensive tracking systems"""
    
    def __init__(self):
        print("Initializing Enhanced SOLAR AI with Tracking Systems...")
        
        self.user_profile = EnhancedUserProfile()
        self.tracking_system = TrackingSystem()
        self.voice_interface = EnhancedVoiceInterface(self.user_profile, self.tracking_system)
        self.drive_manager = EnhancedGoogleDriveManager()
        self.is_running = False
        self.last_daily_reset = datetime.now()
        
        print("✓ User Profile initialized")
        print("✓ Tracking System initialized")
        print("✓ Voice Interface initialized")
        print("✓ Google Drive Manager initialized")
        print(f"✓ Current Level: {self.user_profile.data['level']}, XP: {self.user_profile.data['xp']}")
    
    def check_daily_resets(self):
        """Check and perform daily resets"""
        now = datetime.now()
        if now - self.last_daily_reset >= timedelta(days=1):
            self.user_profile.check_daily_reset()
            self.last_daily_reset = now
            print("Daily reset completed")
    
    def run(self):
        """Main run loop"""
        self.is_running = True
        self.voice_interface.speak("SOLAR AI with tracking systems is now online. Say 'SOLAR' to activate.")
        
        try:
            while self.is_running:
                self.check_daily_resets()
                
                # Listen for wake word
                if self.voice_interface.listen_for_wake_word():
                    self.voice_interface.speak("Yes? I'm listening for your tracking commands.")
                    
                    # Listen for command
                    command = self.voice_interface.listen_for_command()
                    if command:
                        response = self.voice_interface.process_voice_command(command)
                        self.voice_interface.speak(response)
                        
                        # Auto-sync important data to Google Drive
                        if "logged" in response.lower() or "session complete" in response.lower():
                            self.sync_tracking_data()
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"Error in main loop: {e}")
            self.voice_interface.speak("An error occurred. Shutting down.")
            self.shutdown()
    
    def sync_tracking_data(self):
        """Sync tracking data to Google Drive"""
        try:
            # Sync weekly report
            report = self.tracking_system.get_weekly_report()
            report_data = {
                "week_start": report.week_start.isoformat(),
                "week_end": report.week_end.isoformat(),
                "total_study_hours": report.total_study_hours,
                "xp_earned": report.xp_earned,
                "recommendations": report.recommendations
            }
            
            file_name = f"weekly_report_{report.week_start.strftime('%Y%m%d')}.json"
            self.drive_manager.upload_tracking_data(file_name, json.dumps(report_data, indent=2), "Weekly_Reports")
            
        except Exception as e:
            print(f"Error syncing tracking data: {e}")
    
    def shutdown(self):
        """Shutdown the system"""
        self.is_running = False
        self.voice_interface.speak("SOLAR AI tracking system shutting down. Goodbye!")
        print("SOLAR AI shutdown complete.")

# ===== MAIN EXECUTION =====

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SOLAR AI - Advanced Tracking System")
    print("="*60)
    print("\nAvailable voice commands:")
    print("• 'SOLAR, log 2 hours Quantum' - Log study session")
    print("• 'SOLAR, start GATE session' - Start GATE preparation")
    print("• 'SOLAR, end GATE session with 85%' - End GATE session (requires manual input)")
    print("• 'SOLAR, show progress' - Get progress summary")
    print("• 'SOLAR, weekly report' - Get weekly summary")
    print("• 'SOLAR, show IIT Data Science progress' - Specific program progress")
    print("\nFeatures:")
    print("• Quad-degree tracking (IIT Madras DS + RGUKT programs)")
    print("• GATE preparation tracking (5 hrs/day target)")
    print("• XP integration with leveling system")
    print("• Weekly report generation")
    print("• Google Drive auto-sync")
    print("• Voice responses with level/XP prefix")
    print("\n" + "="*60 + "\n")
    
    # Initialize and run
    solar_ai = EnhancedSOLARAI()
    solar_ai.run()