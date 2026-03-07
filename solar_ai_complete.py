# ===== SOLAR AI COMPLETE SYSTEM =====
# Integrated voice-first AI assistant with comprehensive tracking systems
# Features: Solo Leveling mechanics, Quad-degree tracking, GATE preparation, Assignment/Exam tracking

import speech_recognition as sr
import pyttsx3
import json
import os
import datetime
from datetime import datetime, timedelta
import pytz
import threading
import time
import random
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import logging

# Import all tracking modules
from tracking_systems import (
    QuadDegreeTracker, GateTracker, XPCalculator, VoiceResponseTemplates,
    StudySession, Assignment, GateSession, MockTest, DataStorage
)
from mock_test_scheduler import (
    MockTestScheduler, MockTestVoiceCommands, MockTestSchedule, StudyPlan
)
from assignment_exam_tracker import (
    AssignmentExamTracker, AssignmentExamVoiceCommands, Assignment, Exam,
    AssignmentType, ExamType, PriorityLevel, Status, Course
)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ===== CORE CLASSES =====

class UserProfile:
    """Enhanced user profile with tracking integration"""
    
    def __init__(self, data_file: str = "user_profile.json"):
        self.data_file = data_file
        self.profile = self.load_profile()
        self.xp_calculator = XPCalculator()
    
    def load_profile(self) -> Dict:
        """Load user profile from file"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return self.create_default_profile()
    
    def create_default_profile(self) -> Dict:
        """Create default user profile"""
        default_profile = {
            "user_id": "user_001",
            "name": "Student",
            "current_level": 1,
            "total_xp": 0,
            "xp_to_next_level": 1000,
            "daily_xp_earned": 0,
            "last_reset_date": datetime.now().isoformat(),
            "study_streak": 0,
            "max_streak": 0,
            "tracking_enabled": {
                "quad_degree": True,
                "gate_preparation": True,
                "assignments": True,
                "exams": True,
                "mock_tests": True
            },
            "degree_programs": ["IIT_Madras_DS", "RGUKT_AI"],
            "gate_target_score": 85.0,
            "study_goals": {
                "daily_hours": 5.0,
                "weekly_assignments": 3,
                "monthly_mock_tests": 4
            },
            "preferences": {
                "voice_response_style": "encouraging",
                "reminder_frequency": "medium",
                "progress_notifications": True
            }
        }
        
        self.save_profile(default_profile)
        return default_profile
    
    def save_profile(self, profile: Dict = None):
        """Save user profile to file"""
        if profile is None:
            profile = self.profile
        
        with open(self.data_file, 'w') as f:
            json.dump(profile, f, indent=2, default=str)
    
    def add_xp(self, xp_amount: int, activity_type: str) -> bool:
        """Add XP and handle level ups"""
        self.profile["total_xp"] += xp_amount
        self.profile["daily_xp_earned"] += xp_amount
        
        # Check for level up
        leveled_up = False
        while self.profile["total_xp"] >= self.profile["xp_to_next_level"]:
            self.profile["current_level"] += 1
            self.profile["total_xp"] -= self.profile["xp_to_next_level"]
            self.profile["xp_to_next_level"] = self.calculate_xp_for_level(self.profile["current_level"] + 1)
            leveled_up = True
        
        self.save_profile()
        return leveled_up
    
    def calculate_xp_for_level(self, level: int) -> int:
        """Calculate XP required for a level"""
        return 1000 + (level - 1) * 500
    
    def get_level_progress(self) -> Dict:
        """Get current level progress"""
        return {
            "level": self.profile["current_level"],
            "current_xp": self.profile["total_xp"],
            "xp_needed": self.profile["xp_to_next_level"],
            "progress_percentage": (self.profile["total_xp"] / self.profile["xp_to_next_level"]) * 100,
            "daily_xp": self.profile["daily_xp_earned"]
        }
    
    def reset_daily_xp(self):
        """Reset daily XP (called at midnight)"""
        self.profile["daily_xp_earned"] = 0
        self.profile["last_reset_date"] = datetime.now().isoformat()
        self.save_profile()

class EnhancedLevelingSystem:
    """Enhanced leveling system with daily resets and activity tracking"""
    
    def __init__(self):
        self.xp_rates = {
            "study_session": {"base_xp": 50, "time_bonus": 10},
            "assignment_completion": {"base_xp": 100, "grade_bonus": 50},
            "exam_preparation": {"base_xp": 75, "mock_test_bonus": 25},
            "mock_test": {"base_xp": 150, "accuracy_bonus": 100},
            "daily_goal": {"base_xp": 200, "streak_bonus": 100},
            "weekly_milestone": {"base_xp": 500, "consistency_bonus": 200}
        }
        
        self.level_thresholds = {
            1: 1000, 2: 1500, 3: 2000, 4: 2500, 5: 3000,
            6: 3500, 7: 4000, 8: 4500, 9: 5000, 10: 5500
        }
    
    def calculate_study_session_xp(self, duration_minutes: int, subject: str, focus_score: float) -> int:
        """Calculate XP for study session"""
        base_xp = self.xp_rates["study_session"]["base_xp"]
        time_bonus = (duration_minutes // 30) * self.xp_rates["study_session"]["time_bonus"]
        focus_bonus = int(focus_score * 20)  # Up to 20 bonus XP for focus
        
        # Subject-specific bonuses
        subject_bonus = 0
        if subject in ["Quantum", "Advanced ML"]:
            subject_bonus = 25
        elif subject in ["Data Science", "AI"]:
            subject_bonus = 15
        
        return base_xp + time_bonus + focus_bonus + subject_bonus
    
    def calculate_assignment_xp(self, marks_obtained: float, max_marks: float, 
                               difficulty: str, completion_time_days: int) -> int:
        """Calculate XP for assignment completion"""
        base_xp = self.xp_rates["assignment_completion"]["base_xp"]
        
        # Grade-based bonus
        percentage = (marks_obtained / max_marks) * 100
        grade_bonus = 0
        if percentage >= 90:
            grade_bonus = self.xp_rates["assignment_completion"]["grade_bonus"]
        elif percentage >= 80:
            grade_bonus = self.xp_rates["assignment_completion"]["grade_bonus"] // 2
        
        # Difficulty bonus
        difficulty_bonus = {"easy": 0, "medium": 25, "hard": 50}.get(difficulty, 0)
        
        # Timeliness bonus (negative for late submission)
        timeliness_bonus = max(-50, (7 - completion_time_days) * 10)
        
        return base_xp + grade_bonus + difficulty_bonus + timeliness_bonus
    
    def calculate_mock_test_xp(self, accuracy_percentage: float, difficulty_level: str, 
                                completion_time_minutes: int) -> int:
        """Calculate XP for mock test"""
        base_xp = self.xp_rates["mock_test"]["base_xp"]
        
        # Accuracy bonus
        accuracy_bonus = 0
        if accuracy_percentage >= 85:
            accuracy_bonus = self.xp_rates["mock_test"]["accuracy_bonus"]
        elif accuracy_percentage >= 70:
            accuracy_bonus = self.xp_rates["mock_test"]["accuracy_bonus"] // 2
        
        # Difficulty bonus
        difficulty_bonus = {"easy": 0, "medium": 25, "hard": 50, "mixed": 30}.get(difficulty_level, 0)
        
        # Time management bonus (for completing within time)
        time_bonus = 0
        if completion_time_minutes <= 180:  # Completed within 3 hours
            time_bonus = 25
        
        return base_xp + accuracy_bonus + difficulty_bonus + time_bonus
    
    def get_level_progress_description(self, level: int, progress_percentage: float) -> str:
        """Get descriptive text for level progress"""
        if progress_percentage < 25:
            return "Just getting started"
        elif progress_percentage < 50:
            return "Making good progress"
        elif progress_percentage < 75:
            return "More than halfway there"
        elif progress_percentage < 90:
            return "Almost ready to level up"
        else:
            return "On the verge of greatness"

class EnhancedVoiceInterface:
    """Enhanced voice interface with level/XP prefixes and tracking integration"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.microphone = sr.Microphone()
        
        # Configure voice properties
        self.engine.setProperty('rate', 180)  # Speed of speech
        self.engine.setProperty('volume', 0.9)  # Volume level
        
        # Voice response templates
        self.response_templates = VoiceResponseTemplates()
        
        # Command processing
        self.wake_word = "SOLAR"
        self.is_listening = False
        self.current_level = 1
        self.current_xp = 0
        
        # Initialize microphone
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
    
    def set_level_info(self, level: int, xp: int):
        """Update current level and XP for responses"""
        self.current_level = level
        self.current_xp = xp
    
    def speak(self, text: str, include_level: bool = True):
        """Speak text with optional level/XP prefix"""
        if include_level:
            prefix = f"[Level {self.current_level} | XP: {self.current_xp}] "
            full_text = prefix + text
        else:
            full_text = text
        
        logger.info(f"SOLAR: {full_text}")
        self.engine.say(full_text)
        self.engine.runAndWait()
    
    def listen_for_command(self, timeout: int = 5) -> Optional[str]:
        """Listen for voice command"""
        try:
            with self.microphone as source:
                logger.info("Listening for command...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                
                try:
                    command = self.recognizer.recognize_google(audio).lower()
                    logger.info(f"Recognized command: {command}")
                    return command
                except sr.UnknownValueError:
                    logger.warning("Could not understand audio")
                    return None
                except sr.RequestError as e:
                    logger.error(f"Speech recognition error: {e}")
                    return None
        
        except sr.WaitTimeoutError:
            logger.info("Listening timeout")
            return None
    
    def process_wake_word(self, command: str) -> bool:
        """Check if wake word is detected"""
        return self.wake_word.lower() in command
    
    def get_encouraging_response(self, activity_type: str, success: bool = True) -> str:
        """Get encouraging response based on activity"""
        responses = {
            "study_session": {
                True: ["Great study session!", "Excellent focus!", "You're making progress!"],
                False: ["Keep trying!", "Don't give up!", "Next time will be better!"]
            },
            "assignment": {
                True: ["Assignment completed!", "Great work!", "You're on fire!"],
                False: ["Keep working on it!", "You can do it!", "Stay motivated!"]
            },
            "mock_test": {
                True: ["Mock test conquered!", "Outstanding performance!", "You're leveling up!"],
                False: ["Learn from this experience!", "Practice makes perfect!", "Keep pushing forward!"]
            }
        }
        
        activity_responses = responses.get(activity_type, {"True": ["Good job!"], "False": ["Keep going!"]})
        return random.choice(activity_responses[str(success)])

class EnhancedGoogleDriveManager:
    """Enhanced Google Drive integration with auto-sync"""
    
    def __init__(self, credentials_file: str = "gdrive_credentials.json"):
        self.credentials_file = credentials_file
        self.sync_enabled = False
        self.last_sync_time = None
        self.sync_interval_hours = 1  # Auto-sync every hour
        
        # Initialize Google Drive API (placeholder)
        self.service = None
        self.initialize_drive_service()
    
    def initialize_drive_service(self):
        """Initialize Google Drive service"""
        try:
            # Placeholder for Google Drive API initialization
            logger.info("Google Drive service initialized (placeholder)")
            self.sync_enabled = True
        except Exception as e:
            logger.error(f"Failed to initialize Google Drive: {e}")
            self.sync_enabled = False
    
    def auto_sync_data(self, data_files: List[str]) -> bool:
        """Auto-sync data files to Google Drive"""
        if not self.sync_enabled:
            logger.warning("Google Drive sync not enabled")
            return False
        
        try:
            current_time = datetime.now()
            
            # Check if it's time to sync
            if (self.last_sync_time is None or 
                (current_time - self.last_sync_time).total_seconds() >= self.sync_interval_hours * 3600):
                
                logger.info("Starting auto-sync to Google Drive...")
                
                # Sync each data file
                for file_path in data_files:
                    if os.path.exists(file_path):
                        self.upload_file(file_path)
                
                self.last_sync_time = current_time
                logger.info("Auto-sync completed successfully")
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Auto-sync failed: {e}")
            return False
    
    def upload_file(self, file_path: str) -> bool:
        """Upload file to Google Drive"""
        try:
            # Placeholder implementation
            logger.info(f"Uploading {file_path} to Google Drive")
            return True
        except Exception as e:
            logger.error(f"Upload failed for {file_path}: {e}")
            return False

class EnhancedSOLARAI:
    """Complete integrated SOLAR AI system with all tracking modules"""
    
    def __init__(self):
        # Core components
        self.user_profile = UserProfile()
        self.leveling_system = EnhancedLevelingSystem()
        self.voice_interface = EnhancedVoiceInterface()
        self.drive_manager = EnhancedGoogleDriveManager()
        
        # Initialize data storage
        self.data_storage = DataStorage()
        
        # Tracking systems
        self.quad_tracker = QuadDegreeTracker(self.data_storage)
        self.gate_tracker = GateTracker(self.data_storage)
        self.mock_test_scheduler = MockTestScheduler()
        self.assignment_tracker = AssignmentExamTracker()
        
        # Voice command processors
        self.mock_test_voice = MockTestVoiceCommands(self.mock_test_scheduler)
        self.assignment_voice = AssignmentExamVoiceCommands(self.assignment_tracker)
        
        # System state
        self.is_running = False
        self.command_history = []
        self.last_daily_reset = datetime.now()
        
        # Initialize voice interface with current level/XP
        self.update_voice_interface()
    
    def update_voice_interface(self):
        """Update voice interface with current user level/XP"""
        level_info = self.user_profile.get_level_progress()
        self.voice_interface.set_level_info(
            level_info["level"], 
            level_info["current_xp"]
        )
    
    def check_daily_reset(self):
        """Check and perform daily reset if needed"""
        current_time = datetime.now()
        
        if current_time.date() > self.last_daily_reset.date():
            logger.info("Performing daily reset...")
            
            # Reset daily XP
            self.user_profile.reset_daily_xp()
            
            # Update streak
            days_since_last = (current_time.date() - self.last_daily_reset.date()).days
            if days_since_last == 1:  # Consecutive day
                self.user_profile.profile["study_streak"] += 1
                self.user_profile.profile["max_streak"] = max(
                    self.user_profile.profile["study_streak"], 
                    self.user_profile.profile["max_streak"]
                )
            else:  # Broken streak
                self.user_profile.profile["study_streak"] = 0
            
            self.user_profile.save_profile()
            self.last_daily_reset = current_time
            
            logger.info("Daily reset completed")
            self.voice_interface.speak("Daily reset completed! New day, new opportunities!")
    
    def auto_sync_data(self):
        """Auto-sync all tracking data to Google Drive"""
        data_files = [
            "user_profile.json",
            "quad_degree_data.json",
            "gate_data.json",
            "mock_test_schedules.json",
            "assignments.json",
            "exams.json"
        ]
        
        sync_success = self.drive_manager.auto_sync_data(data_files)
        if sync_success:
            logger.info("Data auto-sync completed")
    
    def process_voice_command(self, command: str) -> Tuple[bool, str]:
        """Process voice command and return (success, response)"""
        
        self.command_history.append({
            "timestamp": datetime.now().isoformat(),
            "command": command
        })
        
        # Check for wake word
        if not self.voice_interface.process_wake_word(command):
            return False, ""
        
        # Remove wake word from command
        command = command.replace("solar", "").strip()
        
        logger.info(f"Processing command: {command}")
        
        # ===== QUAD-DEGREE TRACKING COMMANDS =====
        
        if "log" in command and any(degree in command for degree in ["iit", "madras", "data science", "ece", "ai", "ml", "quantum"]):
            return self.process_quad_degree_command(command)
        
        elif "assignment" in command or "exam" in command:
            return self.process_assignment_exam_command(command)
        
        # ===== GATE PREPARATION COMMANDS =====
        
        elif "gate" in command:
            return self.process_gate_command(command)
        
        elif "mock test" in command or "mock" in command:
            return self.process_mock_test_command(command)
        
        # ===== GENERAL COMMANDS =====
        
        elif "status" in command or "progress" in command:
            return self.process_status_command(command)
        
        elif "help" in command or "what can you do" in command:
            return self.process_help_command(command)
        
        elif "stop" in command or "exit" in command:
            return self.process_stop_command(command)
        
        else:
            return False, "I didn't understand that command. Say 'SOLAR, help' for available commands."
    
    def process_quad_degree_command(self, command: str) -> Tuple[bool, str]:
        """Process quad-degree tracking commands"""
        
        try:
            # Parse degree and duration
            degrees = {
                "iit madras": "IIT_Madras_DS",
                "data science": "IIT_Madras_DS",
                "ece": "RGUKT_ECE",
                "ai": "RGUKT_AI",
                "ml": "RGUKT_ML",
                "quantum": "RGUKT_Quantum"
            }
            
            target_degree = None
            for keyword, degree in degrees.items():
                if keyword in command:
                    target_degree = degree
                    break
            
            # Extract hours
            import re
            hours_match = re.search(r'(\d+(?:\.\d+)?)\s*hour', command)
            hours = float(hours_match.group(1)) if hours_match else 1.0
            
            # Log study session
            session = StudySession(
                session_id=f"session_{int(time.time())}",
                degree_program=target_degree or "IIT_Madras_DS",
                subject=target_degree or "General",
                start_time=datetime.now() - timedelta(hours=hours),
                end_time=datetime.now(),
                duration_minutes=int(hours * 60),
                topics_covered=["Voice-logged study session"],
                notes=f"Logged via voice command: {command}"
            )
            
            success = self.quad_tracker.log_study_session(session)
            
            if success:
                # Calculate and add XP
                xp_earned = self.leveling_system.calculate_study_session_xp(
                    int(hours * 60), target_degree or "General", 0.8
                )
                leveled_up = self.user_profile.add_xp(xp_earned, "study_session")
                
                response = f"Logged {hours} hours for {target_degree or 'general studies'}. Earned {xp_earned} XP!"
                if leveled_up:
                    response += f" Level up! You're now level {self.user_profile.profile['current_level']}!"
                
                self.update_voice_interface()
                return True, response
            else:
                return False, "Failed to log study session"
        
        except Exception as e:
            logger.error(f"Quad-degree command error: {e}")
            return False, "Error processing quad-degree command"
    
    def process_assignment_exam_command(self, command: str) -> Tuple[bool, str]:
        """Process assignment and exam tracking commands"""
        
        try:
            response_type, data = self.assignment_voice.process_command(command)
            
            if response_type != "unknown" and data:
                # Add XP for successful commands
                xp_earned = 25  # Base XP for using tracking features
                leveled_up = self.user_profile.add_xp(xp_earned, "assignment_tracking")
                
                response = data.get("message", "Command processed successfully")
                if leveled_up:
                    response += f" Level up! You're now level {self.user_profile.profile['current_level']}!"
                
                self.update_voice_interface()
                return True, response
            else:
                return False, "Could not process assignment/exam command"
        
        except Exception as e:
            logger.error(f"Assignment/exam command error: {e}")
            return False, "Error processing assignment/exam command"
    
    def process_gate_command(self, command: str) -> Tuple[bool, str]:
        """Process GATE preparation commands"""
        
        try:
            if "start" in command:
                # Start GATE session
                session = GateSession(
                    session_id=f"gate_session_{int(time.time())}",
                    subject="Technical",  # Default
                    start_time=datetime.now(),
                    target_accuracy=75.0,
                    study_plan=["Voice-initiated GATE session"]
                )
                
                success = self.gate_tracker.start_session(session)
                
                if success:
                    xp_earned = 50
                    leveled_up = self.user_profile.add_xp(xp_earned, "gate_session")
                    
                    response = "GATE session started! Focus and do your best!"
                    if leveled_up:
                        response += f" Level up! You're now level {self.user_profile.profile['current_level']}!"
                    
                    self.update_voice_interface()
                    return True, response
                else:
                    return False, "Could not start GATE session"
            
            elif "end" in command or "complete" in command:
                # Extract accuracy
                import re
                accuracy_match = re.search(r'(\d+)%', command)
                accuracy = float(accuracy_match.group(1)) if accuracy_match else 75.0
                
                success = self.gate_tracker.end_current_session(accuracy)
                
                if success:
                    xp_earned = self.leveling_system.calculate_mock_test_xp(accuracy, "mixed", 180)
                    leveled_up = self.user_profile.add_xp(xp_earned, "gate_completion")
                    
                    response = f"GATE session completed with {accuracy}% accuracy! Earned {xp_earned} XP!"
                    if leveled_up:
                        response += f" Level up! You're now level {self.user_profile.profile['current_level']}!"
                    
                    self.update_voice_interface()
                    return True, response
                else:
                    return False, "No active GATE session to end"
            
            else:
                return False, "Unknown GATE command. Try 'start GATE session' or 'end GATE session with 85%'"
        
        except Exception as e:
            logger.error(f"GATE command error: {e}")
            return False, "Error processing GATE command"
    
    def process_mock_test_command(self, command: str) -> Tuple[bool, str]:
        """Process mock test scheduling commands"""
        
        try:
            response_type, data = self.mock_test_voice.process_command(command)
            
            if response_type != "unknown" and data:
                # Add XP for mock test activities
                xp_earned = 50  # Base XP for mock test commands
                if response_type == "test_completed":
                    score = data.get("score", 75)
                    xp_earned = self.leveling_system.calculate_mock_test_xp(score, "mixed", 180)
                
                leveled_up = self.user_profile.add_xp(xp_earned, "mock_test")
                
                response = data.get("message", "Mock test command processed")
                if leveled_up:
                    response += f" Level up! You're now level {self.user_profile.profile['current_level']}!"
                
                self.update_voice_interface()
                return True, response
            else:
                return False, "Could not process mock test command"
        
        except Exception as e:
            logger.error(f"Mock test command error: {e}")
            return False, "Error processing mock test command"
    
    def process_status_command(self, command: str) -> Tuple[bool, str]:
        """Process status and progress commands"""
        
        try:
            level_info = self.user_profile.get_level_progress()
            
            response = f"Current status: Level {level_info['level']}, {level_info['current_xp']}/{level_info['xp_needed']} XP. "
            response += f"Daily XP: {level_info['daily_xp']}. "
            response += f"Study streak: {self.user_profile.profile['study_streak']} days. "
            
            # Add tracking summaries
            upcoming_assignments = self.assignment_tracker.get_upcoming_assignments(7)
            upcoming_exams = self.assignment_tracker.get_upcoming_exams(14)
            upcoming_tests = self.mock_test_scheduler.get_upcoming_tests(7)
            
            response += f"Upcoming: {len(upcoming_assignments)} assignments, {len(upcoming_exams)} exams, {len(upcoming_tests)} mock tests."
            
            return True, response
        
        except Exception as e:
            logger.error(f"Status command error: {e}")
            return False, "Error retrieving status"
    
    def process_help_command(self, command: str) -> Tuple[bool, str]:
        """Process help command"""
        
        help_text = """
I can help you with:

📚 QUAD-DEGREE TRACKING:
• 'SOLAR, log 2 hours Quantum studies'
• 'SOLAR, show upcoming assignments'
• 'SOLAR, complete assignment with 85%'

🎯 GATE PREPARATION:
• 'SOLAR, start GATE session'
• 'SOLAR, end GATE session with 82%'
• 'SOLAR, schedule mock test Technical'
• 'SOLAR, show upcoming tests'

📊 PROGRESS:
• 'SOLAR, show my status'
• 'SOLAR, weekly report for AI program'

🎮 LEVELING:
• Earn XP through studying and completing tasks
• Level up by accumulating XP
• Daily streaks for consistent study

Say 'SOLAR' before any command to activate me!
"""
        
        return True, help_text.strip()
    
    def process_stop_command(self, command: str) -> Tuple[bool, str]:
        """Process stop/exit command"""
        self.is_running = False
        return True, "SOLAR AI shutting down. Keep studying and leveling up!"
    
    def run(self):
        """Main system loop"""
        logger.info("SOLAR AI Complete System starting...")
        self.is_running = True
        
        # Welcome message
        level_info = self.user_profile.get_level_progress()
        welcome_msg = f"Welcome back! You're level {level_info['level']} with {level_info['current_xp']} XP."
        self.voice_interface.speak(welcome_msg)
        
        try:
            while self.is_running:
                # Check daily reset
                self.check_daily_reset()
                
                # Auto-sync data
                self.auto_sync_data()
                
                # Listen for commands
                command = self.voice_interface.listen_for_command(timeout=2)
                
                if command:
                    success, response = self.process_voice_command(command)
                    if success:
                        self.voice_interface.speak(response)
                
                # Small delay to prevent CPU overload
                time.sleep(0.1)
        
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
            self.voice_interface.speak("Shutting down SOLAR AI. Goodbye!")
        
        except Exception as e:
            logger.error(f"System error: {e}")
            self.voice_interface.speak("System error encountered. Shutting down.")
        
        finally:
            logger.info("SOLAR AI Complete System stopped")

# ===== MAIN EXECUTION =====

if __name__ == "__main__":
    print("🌟 SOLAR AI Complete System 🌟")
    print("=" * 50)
    print("Comprehensive voice-first AI assistant with:")
    print("• Solo Leveling mechanics")
    print("• Quad-degree tracking (IIT Madras + RGUKT)")
    print("• GATE preparation system")
    print("• Assignment & exam tracking")
    print("• Mock test scheduling")
    print("• Google Drive auto-sync")
    print("• Voice responses with level/XP prefixes")
    print("=" * 50)
    print("\nActivating SOLAR AI...")
    
    try:
        # Initialize and run the complete system
        solar_ai = EnhancedSOLARAI()
        solar_ai.run()
    
    except Exception as e:
        print(f"Failed to start SOLAR AI: {e}")
        print("Please check the logs for details.")
        logger.error(f"Startup error: {e}")