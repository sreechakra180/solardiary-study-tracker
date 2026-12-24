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

import web_data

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
    return render_template('dashboard.html', **web_data.dashboard(user_profile, data_storage, assignment_tracker))

@app.route('/quad-degree')
def quad_degree():
    """Quad-degree tracking page"""
    courses, logged = web_data.courses(assignment_tracker), web_data.sessions(data_storage)
    programs = []
    for name in dict.fromkeys(c['program'] for c in courses):
        mine = [c for c in courses if c['program'] == name]
        hours = sum(x.duration_minutes for x in logged if x.program == name) / 60
        programs.append({'id': name, 'name': name.replace('_', ' '), 'status': 'active' if hours else 'not started', 'progress': min(100, round(hours / 40 * 100)),
                         'completed_courses': 0, 'total_courses': len(mine), 'earned_credits': 0, 'gpa': None})
    rows = [{'id': c['id'], 'name': c['name'], 'code': c['id'], 'program': c['program'].replace('_', ' '), 'credits': c['credits'], 'status': 'in_progress', 'progress': 0, 'grade': None} for c in courses]
    stats = {'total_courses': len(courses), 'completed_courses': 0, 'completion_rate': 0, 'current_gpa': 'N/A', 'total_credits': sum(c['credits'] for c in courses)}
    return render_template('quad_degree.html', stats=stats, programs=programs, recent_courses=rows, get_status_class=lambda status: '', chart_labels=[], completed_data=[], in_progress_data=[], not_started_data=[])

@app.route('/gate-preparation')
def gate_preparation():
    """GATE preparation page"""
    tests = web_data.mock_tests(mock_test_scheduler)
    logged = data_storage.get_gate_sessions()
    return render_template('tracker.html', heading='GATE preparation', icon='bullseye',
        cards=[('Target score', user_profile.profile.get('gate_target_score', 85.0)), ('Practice sessions', len(logged)), ('Mock tests ahead', len(tests))],
        tables=[('Practice sessions', ['Subject', 'Topic', 'Minutes', 'Accuracy'], [[g.subject, g.topic, g.duration_minutes, f'{g.accuracy_percentage:.0f}%'] for g in logged]),
                ('Mock tests ahead', ['Subject', 'Date', 'Level'], [[t['subject'], t['when'].strftime('%d %b %Y'), t['difficulty_level']] for t in tests])])

@app.route('/assignments-exams')
def assignments_exams():
    """Assignments and exams tracking page"""
    ahead, done = web_data.assignments(assignment_tracker), web_data.assignments(assignment_tracker, done=True)
    exams = assignment_tracker.get_upcoming_exams(30)
    options = [(c['id'], c['name']) for c in web_data.courses(assignment_tracker)]
    return render_template('tracker.html', heading='Assignments and exams', icon='tasks',
        cards=[('To do', len(ahead)), ('Completed', len(done)), ('Exams in 30 days', len(exams))],
        form={'endpoint': 'add-assignment', 'button': 'Add assignment', 'fields': [('title', 'Title', 'text', None), ('course', 'Course', 'select', options), ('due_date', 'Due date', 'date', None),
              ('priority', 'Priority', 'select', [(x, x.title()) for x in ('low', 'medium', 'high', 'critical')])]},
        tables=[('To do', ['Title', 'Course', 'Due', 'Priority'], [[a['title'], a['course'], a['due'].strftime('%d %b %Y'), a['priority']] for a in ahead]),
                ('Completed', ['Title', 'Course', 'Marks'], [[a['title'], a['course'], f"{a['marks']} / {a['max_marks']}"] for a in done])])

@app.route('/mock-tests')
def mock_tests():
    """Mock test scheduling page"""
    ahead, done = web_data.mock_tests(mock_test_scheduler), web_data.mock_tests(mock_test_scheduler, done=True)
    return render_template('tracker.html', heading='Mock tests', icon='clock',
        cards=[('Scheduled', len(ahead)), ('Completed', len(done)), ('Target score', user_profile.profile.get('gate_target_score', 85.0))],
        form={'endpoint': 'schedule-mock-test', 'button': 'Schedule test', 'fields': [('subject', 'Subject', 'select', [(x, x) for x in ('Technical', 'Aptitude', 'Mathematics', 'Mixed')]),
              ('scheduled_date', 'Date', 'date', None), ('difficulty_level', 'Level', 'select', [(x, x.title()) for x in ('easy', 'medium', 'hard')])]},
        tables=[('Scheduled', ['Subject', 'Date', 'Level', 'Minutes'], [[t['subject'], t['when'].strftime('%d %b %Y'), t['difficulty_level'], t['duration_minutes']] for t in ahead]),
                ('Completed', ['Subject', 'Date', 'Score', 'Accuracy'], [[t['subject'], t['when'].strftime('%d %b %Y'), t.get('score'), t.get('accuracy_percentage')] for t in done])])

@app.route('/progress')
def progress():
    """Progress page, with the form for logging a study session"""
    logged, level = web_data.sessions(data_storage), user_profile.get_level_progress()
    return render_template('tracker.html', heading='Progress', icon='chart-line',
        cards=[('Level', level['level']), ('XP', f"{level['current_xp']} / {level['xp_needed']}"), ('Hours logged', round(sum(x.duration_minutes for x in logged) / 60, 1))],
        form={'endpoint': 'log-study-session', 'button': 'Log session', 'fields': [('subject', 'Topic', 'text', None), ('degree_program', 'Program', 'select', [(x, x.replace('_', ' ')) for x in user_profile.profile.get('degree_programs', [])]),
              ('duration_minutes', 'Minutes', 'number', None), ('notes', 'Notes', 'text', None)]},
        tables=[('Study sessions', ['Topic', 'Program', 'Minutes', 'XP', 'When'], [[x.topic, x.program.replace('_', ' '), x.duration_minutes, x.xp_earned, x.start_time.strftime('%d %b, %H:%M')] for x in logged])])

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
    """Log a study session, give XP and write a diary entry"""
    try:
        data = request.json
        minutes = int(data.get('duration_minutes') or data.get('duration') or 60)
        program, topic, notes = data.get('degree_program', 'IIT_Madras_DS'), data.get('subject', 'General'), data.get('notes', '')
        success, message, xp_earned = quad_tracker.log_study_session(program, minutes / 60, 'Self Study', topic, notes)
        if not success:
            return jsonify({'success': False, 'error': message})
        now = datetime.now()
        diary_success, diary_message = solar_ai_diary.process_study_session_with_diary({
            'session_id': f'session_{now:%Y%m%d_%H%M%S}', 'program': program, 'topic': topic, 'duration_minutes': minutes, 'notes': notes,
            'start_time': (now - timedelta(minutes=minutes)).isoformat(), 'end_time': now.isoformat()})
        leveled_up = user_profile.add_xp(xp_earned, "study_session")
        return jsonify({'success': True, 'message': message, 'xp_earned': xp_earned, 'leveled_up': leveled_up,
                        'new_level': user_profile.profile['current_level'] if leveled_up else None, 'diary_message': diary_message if diary_success else None})
    except Exception as e:
        logger.error(f"Log study session API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/add-assignment', methods=['POST'])
def add_assignment():
    """API endpoint to add assignment"""
    try:
        return jsonify({'success': True, 'message': 'Assignment added', 'assignment_id': web_data.add_assignment(assignment_tracker, request.json)})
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
        return jsonify({'success': True, 'message': 'Mock test scheduled', 'test_id': web_data.schedule_mock_test(mock_test_scheduler, request.json)})
    except Exception as e:
        logger.error(f"Schedule mock test API error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/complete-mock-test', methods=['POST'])
def complete_mock_test():
    """API endpoint to complete mock test"""
    try:
        data = request.json
        
        success = mock_test_scheduler.complete_mock_test(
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