# ===== SOLAR AI WEB APPLICATION =====
# Flask-based web application with comprehensive tracking systems

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import json
import os
import datetime
from datetime import datetime, timedelta
import threading
import time
import logging
from typing import Dict, List, Optional
import uuid

# Import SOLAR AI modules
from solar_ai_complete import (
    UserProfile, EnhancedLevelingSystem, EnhancedVoiceInterface,
    EnhancedGoogleDriveManager, QuadDegreeTracker, GateTracker,
    MockTestScheduler, AssignmentExamTracker
)
from tracking_systems import StudySession, Assignment, GateSession, MockTest, DataStorage
from mock_test_scheduler import MockTestSchedule, StudyPlan
from assignment_exam_tracker import Assignment, Exam, AssignmentType, ExamType
from diary_system import DiaryTransformer, DiaryEntry, DiaryEntryType, EnhancedSOLARAIWithDiary

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'solar-ai-secret-key-2024'
app.config['SESSION_TYPE'] = 'filesystem'

# Initialize extensions
socketio = SocketIO(app, cors_allowed_origins="*")
CORS(app)

# ===== GLOBAL INSTANCES =====

# Core SOLAR AI components
user_profile = UserProfile()
leveling_system = EnhancedLevelingSystem()
google_drive = EnhancedGoogleDriveManager()

# Initialize tracking systems
data_storage = DataStorage()
quad_tracker = QuadDegreeTracker(data_storage)
gate_tracker = GateTracker(data_storage)
mock_test_scheduler = MockTestScheduler()
assignment_tracker = AssignmentExamTracker()

# Initialize diary system
solar_ai_diary = EnhancedSOLARAIWithDiary()
solar_ai_diary.user_profile = user_profile

# Web-specific components
active_sessions = {}  # Store active user sessions
voice_commands = []   # Store recent voice commands

# ===== ROUTES =====

@app.route('/')
def index():
    """Main dashboard page"""
    try:
        # Get current user data
        level_info = user_profile.get_level_progress()
        
        # Get dashboard data
        dashboard_data = {
            'level': level_info['level'],
            'current_xp': level_info['current_xp'],
            'xp_needed': level_info['xp_needed'],
            'progress_percentage': level_info['progress_percentage'],
            'daily_xp': level_info['daily_xp'],
            'study_streak': user_profile.profile.get('study_streak', 0),
            'max_streak': user_profile.profile.get('max_streak', 0),
            'tracking_enabled': user_profile.profile.get('tracking_enabled', {}),
            'degree_programs': user_profile.profile.get('degree_programs', []),
            'gate_target_score': user_profile.profile.get('gate_target_score', 85.0)
        }
        
        return render_template('index.html', dashboard_data=dashboard_data)
    
    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        return render_template('error.html', error=str(e))

@app.route('/quad-degree')
def quad_degree():
    """Quad-degree tracking page"""
    try:
        # Get quad-degree data
        study_sessions = quad_tracker.get_all_sessions()
        assignments = assignment_tracker.get_assignments_by_program("IIT_Madras_DS")
        
        quad_data = {
            'study_sessions': study_sessions,
            'assignments': assignments,
            'degree_programs': ["IIT_Madras_DS", "RGUKT_ECE", "RGUKT_AI", "RGUKT_ML", "RGUKT_Quantum"],
            'subjects': {
                "IIT_Madras_DS": ["Data Science", "Machine Learning", "Statistics", "Python", "R"],
                "RGUKT_ECE": ["Digital Electronics", "Analog Circuits", "Signals & Systems", "Communication"],
                "RGUKT_AI": ["Artificial Intelligence", "Neural Networks", "Deep Learning", "Computer Vision"],
                "RGUKT_ML": ["Machine Learning", "Pattern Recognition", "Data Mining", "Optimization"],
                "RGUKT_Quantum": ["Quantum Mechanics", "Quantum Computing", "Quantum Algorithms"]
            }
        }
        
        return render_template('quad_degree.html', quad_data=quad_data)
    
    except Exception as e:
        logger.error(f"Quad-degree page error: {e}")
        return render_template('error.html', error=str(e))

@app.route('/gate-preparation')
def gate_preparation():
    """GATE preparation page"""
    try:
        # Get GATE data
        gate_sessions = gate_tracker.get_all_sessions()
        mock_tests = mock_test_scheduler.get_upcoming_tests(30)
        study_plans = mock_test_scheduler.get_active_plans()
        
        gate_data = {
            'gate_sessions': gate_sessions,
            'mock_tests': mock_tests,
            'study_plans': study_plans,
            'subjects': ["Technical", "Aptitude", "Mathematics", "General Aptitude"],
            'target_score': user_profile.profile.get('gate_target_score', 85.0),
            'daily_hours_target': user_profile.profile.get('study_goals', {}).get('daily_hours', 5.0)
        }
        
        return render_template('gate_preparation.html', gate_data=gate_data)
    
    except Exception as e:
        logger.error(f"GATE preparation page error: {e}")
        return render_template('error.html', error=str(e))

@app.route('/assignments-exams')
def assignments_exams():
    """Assignments and exams tracking page"""
    try:
        # Get assignment and exam data
        upcoming_assignments = assignment_tracker.get_upcoming_assignments(30)
        upcoming_exams = assignment_tracker.get_upcoming_exams(30)
        completed_assignments = assignment_tracker.get_completed_assignments(30)
        
        assignments_data = {
            'upcoming_assignments': upcoming_assignments,
            'upcoming_exams': upcoming_exams,
            'completed_assignments': completed_assignments,
            'assignment_types': ["Homework", "Project", "Lab", "Quiz", "Presentation"],
            'exam_types': ["Midterm", "Final", "Quiz", "Lab Exam", "Oral Exam"],
            'priority_levels': ["Low", "Medium", "High", "Critical"],
            'courses': assignment_tracker.get_all_courses()
        }
        
        return render_template('assignments_exams.html', assignments_data=assignments_data)
    
    except Exception as e:
        logger.error(f"Assignments/Exams page error: {e}")
        return render_template('error.html', error=str(e))

@app.route('/mock-tests')
def mock_tests():
    """Mock test scheduling page"""
    try:
        # Get mock test data
        scheduled_tests = mock_test_scheduler.get_upcoming_tests(30)
        completed_tests = mock_test_scheduler.get_completed_tests(30)
        study_plans = mock_test_scheduler.get_active_plans()
        
        mock_test_data = {
            'scheduled_tests': scheduled_tests,
            'completed_tests': completed_tests,
            'study_plans': study_plans,
            'subjects': ["Technical", "Aptitude", "Mathematics", "Mixed"],
            'difficulty_levels': ["Easy", "Medium", "Hard", "Mixed"],
            'target_score': user_profile.profile.get('gate_target_score', 85.0)
        }
        
        return render_template('mock_tests.html', mock_test_data=mock_test_data)
    
    except Exception as e:
        logger.error(f"Mock tests page error: {e}")
        return render_template('error.html', error=str(e))

@app.route('/progress')
def progress():
    """Progress visualization page"""
    try:
        # Get progress data
        level_info = user_profile.get_level_progress()
        study_sessions = quad_tracker.get_all_sessions()
        gate_sessions = gate_tracker.get_all_sessions()
        
        progress_data = {
            'level_info': level_info,
            'study_sessions': study_sessions,
            'gate_sessions': gate_sessions,
            'study_streak': user_profile.profile.get('study_streak', 0),
            'max_streak': user_profile.profile.get('max_streak', 0),
            'daily_goals': user_profile.profile.get('study_goals', {})
        }
        
        return render_template('progress.html', progress_data=progress_data)
    
    except Exception as e:
        logger.error(f"Progress page error: {e}")
        return render_template('error.html', error=str(e))

@app.route('/voice-command')
def voice_command():
    """Voice command interface page"""
    return render_template('voice_command.html')

@app.route('/diary')
def diary():
    """Diary view page"""
    return render_template('diary.html')

@app.route('/api/diary/entries')
def get_diary_entries():
    """Get diary entries with optional filtering"""
    try:
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        entry_type = request.args.get('entry_type')
        
        # Convert date strings to datetime objects
        start_dt = datetime.fromisoformat(start_date) if start_date else None
        end_dt = datetime.fromisoformat(end_date) if end_date else None
        
        # Convert entry type string to enum
        entry_type_enum = DiaryEntryType(entry_type) if entry_type else None
        
        # Get filtered entries
        entries = solar_ai_diary.get_diary_entries(
            start_date=start_dt,
            end_date=end_dt,
            entry_type=entry_type_enum
        )
        
        # Convert entries to JSON-serializable format
        entries_data = []
        for entry in entries:
            entries_data.append({
                'entry_id': entry.entry_id,
                'date': entry.date.isoformat(),
                'entry_type': entry.entry_type.value,
                'title': entry.title,
                'content': entry.content,
                'emotional_tone': entry.emotional_tone.value,
                'tags': entry.tags,
                'xp_suggested': entry.xp_suggested,
                'xp_reasoning': entry.xp_reasoning,
                'reflection_prompts': entry.reflection_prompts,
                'weather': entry.weather,
                'mood': entry.mood,
                'location': entry.location
            })
        
        return jsonify({
            'success': True,
            'entries': entries_data,
            'total_entries': len(entries_data)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/diary/summary/<date>')
def get_diary_summary(date):
    """Get diary summary for a specific date"""
    try:
        # Parse date string
        summary_date = datetime.fromisoformat(date)
        
        # Generate summary
        summary = solar_ai_diary.get_diary_summary(summary_date)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/diary/study-session', methods=['POST'])
def log_study_session_with_diary():
    """Log study session and create diary entry with AI point assignment"""
    try:
        # Get session data from request
        session_data = request.json
        
        # Process with diary system
        success, message = solar_ai_diary.process_study_session_with_diary(session_data)
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            })
        else:
            return jsonify({
                'success': False,
                'error': message
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ===== API ROUTES =====

@app.route('/api/log-study-session', methods=['POST'])
def log_study_session():
    """API endpoint to log study session"""
    try:
        data = request.json
        
        session = StudySession(
            session_id=f"session_{int(time.time())}",
            degree_program=data.get('degree_program', 'IIT_Madras_DS'),
            subject=data.get('subject', 'General'),
            start_time=datetime.now() - timedelta(minutes=data.get('duration_minutes', 60)),
            end_time=datetime.now(),
            duration_minutes=data.get('duration_minutes', 60),
            topics_covered=data.get('topics_covered', []),
            notes=data.get('notes', '')
        )
        
        # Log with quad tracker
        success = quad_tracker.log_study_session(session)
        
        # Process with diary system for AI point assignment
        session_data = {
            'session_id': session.session_id,
            'program': session.degree_program,
            'topic': session.subject,
            'duration_minutes': session.duration_minutes,
            'start_time': session.start_time.isoformat(),
            'end_time': session.end_time.isoformat(),
            'notes': session.notes,
            'topics_covered': session.topics_covered
        }
        diary_success, diary_message = solar_ai_diary.process_study_session_with_diary(session_data)
        
        if success:
            # Calculate XP using AI-suggested points if available
            if diary_success:
                import re
                xp_match = re.search(r'(\d+) XP', diary_message)
                xp_earned = int(xp_match.group(1)) if xp_match else leveling_system.calculate_study_session_xp(
                    session.duration_minutes, session.subject, data.get('focus_score', 0.8)
                )
            else:
                xp_earned = leveling_system.calculate_study_session_xp(
                    session.duration_minutes, session.subject, data.get('focus_score', 0.8)
                )
            
            leveled_up = user_profile.add_xp(xp_earned, "study_session")
            
            return jsonify({
                'success': True,
                'xp_earned': xp_earned,
                'leveled_up': leveled_up,
                'new_level': user_profile.profile['current_level'] if leveled_up else None,
                'diary_message': diary_message if diary_success else None
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to log session'})
    
    except Exception as e:
        logger.error(f"Log study session API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/add-assignment', methods=['POST'])
def add_assignment():
    """API endpoint to add assignment"""
    try:
        data = request.json
        
        assignment = Assignment(
            assignment_id=f"assignment_{int(time.time())}",
            title=data['title'],
            course=data['course'],
            assignment_type=AssignmentType(data.get('assignment_type', 'Homework')),
            due_date=datetime.fromisoformat(data['due_date']),
            priority=PriorityLevel(data.get('priority', 'Medium')),
            max_marks=data.get('max_marks', 100),
            description=data.get('description', ''),
            requirements=data.get('requirements', [])
        )
        
        success = assignment_tracker.add_assignment(assignment)
        
        return jsonify({
            'success': success,
            'assignment_id': assignment.assignment_id
        })
    
    except Exception as e:
        logger.error(f"Add assignment API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/complete-assignment', methods=['POST'])
def complete_assignment():
    """API endpoint to complete assignment"""
    try:
        data = request.json
        
        success = assignment_tracker.complete_assignment(
            data['assignment_id'],
            data['marks_obtained'],
            data.get('completion_time_days', 7),
            data.get('notes', '')
        )
        
        if success:
            # Calculate XP
            assignment = assignment_tracker.get_assignment(data['assignment_id'])
            xp_earned = leveling_system.calculate_assignment_xp(
                data['marks_obtained'],
                assignment.max_marks,
                assignment.assignment_type.value,
                data.get('completion_time_days', 7)
            )
            leveled_up = user_profile.add_xp(xp_earned, "assignment_completion")
            
            return jsonify({
                'success': True,
                'xp_earned': xp_earned,
                'leveled_up': leveled_up,
                'new_level': user_profile.profile['current_level'] if leveled_up else None
            })
        else:
            return jsonify({'success': False, 'error': 'Assignment not found'})
    
    except Exception as e:
        logger.error(f"Complete assignment API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/start-gate-session', methods=['POST'])
def start_gate_session():
    """API endpoint to start GATE session"""
    try:
        data = request.json
        
        gate_session = GateSession(
            session_id=f"gate_session_{int(time.time())}",
            subject=data.get('subject', 'Technical'),
            start_time=datetime.now(),
            target_accuracy=data.get('target_accuracy', 75.0),
            study_plan=data.get('study_plan', [])
        )
        
        success = gate_tracker.start_session(gate_session)
        
        if success:
            xp_earned = 50
            leveled_up = user_profile.add_xp(xp_earned, "gate_session")
            
            return jsonify({
                'success': True,
                'session_id': gate_session.session_id,
                'xp_earned': xp_earned,
                'leveled_up': leveled_up
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to start session'})
    
    except Exception as e:
        logger.error(f"Start GATE session API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/end-gate-session', methods=['POST'])
def end_gate_session():
    """API endpoint to end GATE session"""
    try:
        data = request.json
        
        success = gate_tracker.end_current_session(data['accuracy'])
        
        if success:
            xp_earned = leveling_system.calculate_mock_test_xp(
                data['accuracy'], "mixed", 180
            )
            leveled_up = user_profile.add_xp(xp_earned, "gate_completion")
            
            return jsonify({
                'success': True,
                'xp_earned': xp_earned,
                'leveled_up': leveled_up,
                'new_level': user_profile.profile['current_level'] if leveled_up else None
            })
        else:
            return jsonify({'success': False, 'error': 'No active session'})
    
    except Exception as e:
        logger.error(f"End GATE session API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/schedule-mock-test', methods=['POST'])
def schedule_mock_test():
    """API endpoint to schedule mock test"""
    try:
        data = request.json
        
        mock_test = MockTest(
            test_id=f"mock_test_{int(time.time())}",
            subject=data['subject'],
            scheduled_date=datetime.fromisoformat(data['scheduled_date']),
            duration_minutes=data.get('duration_minutes', 180),
            difficulty_level=data.get('difficulty_level', 'Medium'),
            target_score=data.get('target_score', user_profile.profile.get('gate_target_score', 85.0)),
            topics=data.get('topics', [])
        )
        
        success = mock_test_scheduler.schedule_test(mock_test)
        
        return jsonify({
            'success': success,
            'test_id': mock_test.test_id
        })
    
    except Exception as e:
        logger.error(f"Schedule mock test API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/complete-mock-test', methods=['POST'])
def complete_mock_test():
    """API endpoint to complete mock test"""
    try:
        data = request.json
        
        success = mock_test_scheduler.complete_test(
            data['test_id'],
            data['score_obtained'],
            data.get('accuracy_percentage', 75.0),
            data.get('completion_time_minutes', 180),
            data.get('notes', '')
        )
        
        if success:
            xp_earned = leveling_system.calculate_mock_test_xp(
                data.get('accuracy_percentage', 75.0),
                data.get('difficulty_level', 'Medium'),
                data.get('completion_time_minutes', 180)
            )
            leveled_up = user_profile.add_xp(xp_earned, "mock_test")
            
            return jsonify({
                'success': True,
                'xp_earned': xp_earned,
                'leveled_up': leveled_up,
                'new_level': user_profile.profile['current_level'] if leveled_up else None
            })
        else:
            return jsonify({'success': False, 'error': 'Test not found'})
    
    except Exception as e:
        logger.error(f"Complete mock test API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/user-profile', methods=['GET', 'POST'])
def user_profile_api():
    """API endpoint for user profile"""
    try:
        if request.method == 'GET':
            return jsonify({
                'success': True,
                'profile': user_profile.profile
            })
        
        elif request.method == 'POST':
            data = request.json
            
            # Update profile
            for key, value in data.items():
                if key in user_profile.profile:
                    user_profile.profile[key] = value
            
            user_profile.save_profile()
            
            return jsonify({
                'success': True,
                'message': 'Profile updated successfully'
            })
    
    except Exception as e:
        logger.error(f"User profile API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/voice-command', methods=['POST'])
def voice_command_api():
    """API endpoint for voice commands"""
    try:
        data = request.json
        command = data.get('command', '').lower()
        
        if not command:
            return jsonify({'success': False, 'error': 'No command provided'})
        
        # Process voice command (simplified version of SOLAR AI voice processing)
        response = process_web_voice_command(command)
        
        # Add to command history
        voice_commands.append({
            'timestamp': datetime.now().isoformat(),
            'command': command,
            'response': response['response']
        })
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Voice command API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

# ===== VOICE COMMAND PROCESSING =====

def process_web_voice_command(command: str) -> Dict:
    """Process voice command for web interface"""
    try:
        # Check for wake word
        if 'solar' not in command:
            return {
                'success': False,
                'response': 'Please say "SOLAR" before your command.'
            }
        
        # Remove wake word
        command = command.replace('solar', '').strip()
        
        # Study session logging
        if 'log' in command and 'hour' in command:
            import re
            hours_match = re.search(r'(\d+(?:\.\d+)?)\s*hour', command)
            if hours_match:
                hours = float(hours_match.group(1))
                
                # Create study session
                study_session = StudySession(
                    session_id=f"session_{int(time.time())}",
                    degree_program="IIT_Madras_DS",
                    subject="Web-logged session",
                    start_time=datetime.now() - timedelta(hours=hours),
                    end_time=datetime.now(),
                    duration_minutes=int(hours * 60),
                    topics_covered=[f"Web session: {hours} hours"],
                    notes=f"Logged via web voice: {command}"
                )
                
                success = quad_tracker.log_study_session(study_session)
                
                if success:
                    xp_earned = leveling_system.calculate_study_session_xp(
                        int(hours * 60), "General", 0.8
                    )
                    leveled_up = user_profile.add_xp(xp_earned, "study_session")
                    
                    response = f"Logged {hours} hours. Earned {xp_earned} XP!"
                    if leveled_up:
                        response += f" Level up! You're now level {user_profile.profile['current_level']}!"
                    
                    return {
                        'success': True,
                        'response': response,
                        'xp_earned': xp_earned,
                        'leveled_up': leveled_up
                    }
        
        # Status check
        elif 'status' in command or 'progress' in command:
            level_info = user_profile.get_level_progress()
            response = f"Level {level_info['level']}, {level_info['current_xp']}/{level_info['xp_needed']} XP. Daily XP: {level_info['daily_xp']}."
            
            return {
                'success': True,
                'response': response
            }
        
        # Help
        elif 'help' in command:
            return {
                'success': True,
                'response': "Try: 'SOLAR log 2 hours' or 'SOLAR show status'"
            }
        
        return {
            'success': False,
            'response': "I didn't understand that. Try 'SOLAR help' for commands."
        }
    
    except Exception as e:
        logger.error(f"Voice processing error: {e}")
        return {
            'success': False,
            'response': "Error processing command."
        }

# ===== SOCKET.IO EVENTS =====

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info("Client connected")
    emit('connected', {'message': 'Connected to SOLAR AI'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info("Client disconnected")

@socketio.on('voice_command')
def handle_voice_command(data):
    """Handle real-time voice commands"""
    try:
        command = data.get('command', '').lower()
        
        if command:
            response = process_web_voice_command(command)
            emit('voice_response', response)
    
    except Exception as e:
        logger.error(f"Socket voice command error: {e}")
        emit('voice_response', {
            'success': False,
            'response': "Error processing voice command."
        })

@socketio.on('request_update')
def handle_request_update(data):
    """Handle real-time update requests"""
    try:
        update_type = data.get('type', 'dashboard')
        
        if update_type == 'dashboard':
            level_info = user_profile.get_level_progress()
            emit('dashboard_update', {
                'level': level_info['level'],
                'current_xp': level_info['current_xp'],
                'progress_percentage': level_info['progress_percentage'],
                'daily_xp': level_info['daily_xp'],
                'study_streak': user_profile.profile.get('study_streak', 0)
            })
        
        elif update_type == 'quad_degree':
            study_sessions = quad_tracker.get_all_sessions()
            emit('quad_degree_update', {
                'study_sessions': study_sessions
            })
        
        elif update_type == 'gate_preparation':
            gate_sessions = gate_tracker.get_all_sessions()
            mock_tests = mock_test_scheduler.get_upcoming_tests(30)
            emit('gate_preparation_update', {
                'gate_sessions': gate_sessions,
                'mock_tests': mock_tests
            })
    
    except Exception as e:
        logger.error(f"Update request error: {e}")

# ===== BACKGROUND TASKS =====

def background_sync():
    """Background task for data synchronization"""
    while True:
        try:
            # Auto-sync data every hour
            data_files = [
                "user_profile.json",
                "quad_degree_data.json",
                "gate_data.json",
                "mock_test_schedules.json",
                "assignments.json",
                "exams.json"
            ]
            
            google_drive.auto_sync_data(data_files)
            
            # Check daily reset
            current_time = datetime.now()
            if current_time.hour == 0 and current_time.minute == 0:
                # Perform daily reset
                user_profile.reset_daily_xp()
                logger.info("Daily reset completed")
            
            time.sleep(3600)  # Sleep for 1 hour
        
        except Exception as e:
            logger.error(f"Background sync error: {e}")
            time.sleep(3600)

# ===== MAIN EXECUTION =====

if __name__ == '__main__':
    print("🌟 SOLAR AI Web Application Starting...")
    print("=" * 50)
    print("Web Interface: http://localhost:5000")
    print("Real-time Features: WebSocket enabled")
    print("Voice Commands: Web Speech API integrated")
    print("=" * 50)
    
    # Start background sync thread
    sync_thread = threading.Thread(target=background_sync, daemon=True)
    sync_thread.start()
    
    # Run Flask app with SocketIO
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)