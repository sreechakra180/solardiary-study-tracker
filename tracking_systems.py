# ===== SOLAR AI TRACKING SYSTEMS =====
# Comprehensive tracking for quad-degree progress and GATE preparation

import json
import os
import datetime
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import pytz

class DegreeProgram(Enum):
    IIT_MADRAS_DS = "IIT Madras Data Science"
    RGUKT_ECE = "RGUKT ECE"
    RGUKT_AI = "RGUKT AI"
    RGUKT_ML = "RGUKT ML"
    RGUKT_QUANTUM = "RGUKT Quantum"

class GateSubject(Enum):
    TECHNICAL = "Technical"
    APTITUDE = "Aptitude"
    MATHEMATICS = "Mathematics"
    VERBAL = "Verbal"

class SessionType(Enum):
    STUDY = "Study"
    ASSIGNMENT = "Assignment"
    EXAM = "Exam"
    MOCK_TEST = "Mock Test"
    REVISION = "Revision"

@dataclass
class StudySession:
    session_id: str
    program: str
    session_type: str
    duration_minutes: int
    start_time: datetime
    end_time: datetime
    topic: str
    notes: str = ""
    xp_earned: int = 0

@dataclass
class Assignment:
    assignment_id: str
    program: str
    title: str
    due_date: datetime
    status: str  # "pending", "in_progress", "completed", "submitted"
    priority: str  # "low", "medium", "high"
    estimated_hours: int
    completed_hours: int = 0
    grade: Optional[str] = None
    submission_date: Optional[datetime] = None

@dataclass
class Exam:
    exam_id: str
    program: str
    subject: str
    exam_date: datetime
    duration_hours: int
    topics_covered: List[str]
    preparation_status: str  # "not_started", "in_progress", "ready"
    target_score: Optional[float] = None
    actual_score: Optional[float] = None

@dataclass
class GateSession:
    session_id: str
    subject: str
    duration_minutes: int
    start_time: datetime
    end_time: datetime
    questions_attempted: int
    questions_correct: int
    accuracy_percentage: float
    topic: str
    xp_earned: int = 0

@dataclass
class MockTest:
    test_id: str
    test_date: datetime
    total_questions: int
    correct_answers: int
    accuracy_percentage: float
    time_taken_minutes: int
    subject_breakdown: Dict[str, Dict[str, int]]  # subject: {attempted, correct}
    xp_earned: int = 0

@dataclass
class WeeklyReport:
    week_start: datetime
    week_end: datetime
    total_study_hours: float
    program_breakdown: Dict[str, float]
    assignment_completion_rate: float
    exam_preparation_status: Dict[str, str]
    gate_progress: Dict[str, any]
    xp_earned: int
    recommendations: List[str]

class DataStorage:
    def __init__(self, base_path: str = "tracking_data"):
        self.base_path = base_path
        self.sessions_file = os.path.join(base_path, "study_sessions.json")
        self.assignments_file = os.path.join(base_path, "assignments.json")
        self.exams_file = os.path.join(base_path, "exams.json")
        self.gate_sessions_file = os.path.join(base_path, "gate_sessions.json")
        self.mock_tests_file = os.path.join(base_path, "mock_tests.json")
        self.reports_file = os.path.join(base_path, "weekly_reports.json")
        
        os.makedirs(base_path, exist_ok=True)
        self._initialize_files()
    
    def _initialize_files(self):
        files = [
            self.sessions_file,
            self.assignments_file,
            self.exams_file,
            self.gate_sessions_file,
            self.mock_tests_file,
            self.reports_file
        ]
        
        for file_path in files:
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    json.dump([], f)
    
    def _load_data(self, file_path: str):
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_data(self, file_path: str, data):
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def add_study_session(self, session: StudySession):
        data = self._load_data(self.sessions_file)
        session_dict = asdict(session)
        session_dict['start_time'] = session.start_time.isoformat()
        session_dict['end_time'] = session.end_time.isoformat()
        data.append(session_dict)
        self._save_data(self.sessions_file, data)
    
    def get_study_sessions(self, program: Optional[str] = None, 
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[StudySession]:
        data = self._load_data(self.sessions_file)
        sessions = []
        
        for item in data:
            session = StudySession(
                session_id=item['session_id'],
                program=item['program'],
                session_type=item['session_type'],
                duration_minutes=item['duration_minutes'],
                start_time=datetime.fromisoformat(item['start_time']),
                end_time=datetime.fromisoformat(item['end_time']),
                topic=item['topic'],
                notes=item.get('notes', ''),
                xp_earned=item.get('xp_earned', 0)
            )
            
            if program and session.program != program:
                continue
            if start_date and session.start_time < start_date:
                continue
            if end_date and session.start_time > end_date:
                continue
                
            sessions.append(session)
        
        return sessions
    
    def add_assignment(self, assignment: Assignment):
        data = self._load_data(self.assignments_file)
        assignment_dict = asdict(assignment)
        assignment_dict['due_date'] = assignment.due_date.isoformat()
        if assignment.submission_date:
            assignment_dict['submission_date'] = assignment.submission_date.isoformat()
        data.append(assignment_dict)
        self._save_data(self.assignments_file, data)
    
    def get_assignments(self, program: Optional[str] = None,
                       status: Optional[str] = None) -> List[Assignment]:
        data = self._load_data(self.assignments_file)
        assignments = []
        
        for item in data:
            assignment = Assignment(
                assignment_id=item['assignment_id'],
                program=item['program'],
                title=item['title'],
                due_date=datetime.fromisoformat(item['due_date']),
                status=item['status'],
                priority=item['priority'],
                estimated_hours=item['estimated_hours'],
                completed_hours=item.get('completed_hours', 0),
                grade=item.get('grade'),
                submission_date=datetime.fromisoformat(item['submission_date']) if item.get('submission_date') else None
            )
            
            if program and assignment.program != program:
                continue
            if status and assignment.status != status:
                continue
                
            assignments.append(assignment)
        
        return assignments
    
    def add_gate_session(self, session: GateSession):
        data = self._load_data(self.gate_sessions_file)
        session_dict = asdict(session)
        session_dict['start_time'] = session.start_time.isoformat()
        session_dict['end_time'] = session.end_time.isoformat()
        data.append(session_dict)
        self._save_data(self.gate_sessions_file, data)
    
    def get_gate_sessions(self, subject: Optional[str] = None,
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None) -> List[GateSession]:
        data = self._load_data(self.gate_sessions_file)
        sessions = []
        
        for item in data:
            session = GateSession(
                session_id=item['session_id'],
                subject=item['subject'],
                duration_minutes=item['duration_minutes'],
                start_time=datetime.fromisoformat(item['start_time']),
                end_time=datetime.fromisoformat(item['end_time']),
                questions_attempted=item['questions_attempted'],
                questions_correct=item['questions_correct'],
                accuracy_percentage=item['accuracy_percentage'],
                topic=item['topic'],
                xp_earned=item.get('xp_earned', 0)
            )
            
            if subject and session.subject != subject:
                continue
            if start_date and session.start_time < start_date:
                continue
            if end_date and session.start_time > end_date:
                continue
                
            sessions.append(session)
        
        return sessions
    
    def add_mock_test(self, test: MockTest):
        data = self._load_data(self.mock_tests_file)
        test_dict = asdict(test)
        test_dict['test_date'] = test.test_date.isoformat()
        data.append(test_dict)
        self._save_data(self.mock_tests_file, data)
    
    def get_mock_tests(self, start_date: Optional[datetime] = None,
                      end_date: Optional[datetime] = None) -> List[MockTest]:
        data = self._load_data(self.mock_tests_file)
        tests = []
        
        for item in data:
            test = MockTest(
                test_id=item['test_id'],
                test_date=datetime.fromisoformat(item['test_date']),
                total_questions=item['total_questions'],
                correct_answers=item['correct_answers'],
                accuracy_percentage=item['accuracy_percentage'],
                time_taken_minutes=item['time_taken_minutes'],
                subject_breakdown=item['subject_breakdown'],
                xp_earned=item.get('xp_earned', 0)
            )
            
            if start_date and test.test_date < start_date:
                continue
            if end_date and test.test_date > end_date:
                continue
                
            tests.append(test)
        
        return tests

class QuadDegreeTracker:
    def __init__(self, data_storage: DataStorage):
        self.data_storage = data_storage
        self.xp_calculator = XPCalculator()
    
    def log_study_session(self, program: str, duration_hours: float, 
                         session_type: str, topic: str, notes: str = "") -> Tuple[bool, str, int]:
        """Log a study session and return (success, message, xp_earned)"""
        try:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            start_time = datetime.now() - timedelta(hours=duration_hours)
            end_time = datetime.now()
            duration_minutes = int(duration_hours * 60)
            
            xp_earned = self.xp_calculator.calculate_study_xp(program, duration_minutes, session_type)
            
            session = StudySession(
                session_id=session_id,
                program=program,
                session_type=session_type,
                duration_minutes=duration_minutes,
                start_time=start_time,
                end_time=end_time,
                topic=topic,
                notes=notes,
                xp_earned=xp_earned
            )
            
            self.data_storage.add_study_session(session)
            
            message = f"Logged {duration_hours} hours for {program} - {topic}. Earned {xp_earned} XP!"
            return True, message, xp_earned
            
        except Exception as e:
            return False, f"Error logging session: {str(e)}", 0
    
    def get_program_progress(self, program: str, days: int = 7) -> Dict:
        """Get progress summary for a specific program"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        sessions = self.data_storage.get_study_sessions(program, start_date, end_date)
        assignments = self.data_storage.get_assignments(program)
        
        total_hours = sum(session.duration_minutes for session in sessions) / 60
        total_xp = sum(session.xp_earned for session in sessions)
        
        session_breakdown = {}
        for session in sessions:
            session_type = session.session_type
            session_breakdown[session_type] = session_breakdown.get(session_type, 0) + session.duration_minutes
        
        pending_assignments = [a for a in assignments if a.status in ["pending", "in_progress"]]
        completed_assignments = [a for a in assignments if a.status == "completed"]
        
        return {
            "program": program,
            "total_hours": total_hours,
            "total_sessions": len(sessions),
            "total_xp": total_xp,
            "session_breakdown": {k: v/60 for k, v in session_breakdown.items()},
            "pending_assignments": len(pending_assignments),
            "completed_assignments": len(completed_assignments),
            "avg_session_duration": total_hours / len(sessions) if sessions else 0
        }
    
    def add_assignment(self, program: str, title: str, due_date: datetime,
                      priority: str, estimated_hours: int) -> Tuple[bool, str]:
        """Add a new assignment"""
        try:
            assignment_id = f"assignment_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            assignment = Assignment(
                assignment_id=assignment_id,
                program=program,
                title=title,
                due_date=due_date,
                status="pending",
                priority=priority,
                estimated_hours=estimated_hours
            )
            
            self.data_storage.add_assignment(assignment)
            
            days_until_due = (due_date - datetime.now()).days
            message = f"Added assignment '{title}' for {program}. Due in {days_until_due} days."
            return True, message
            
        except Exception as e:
            return False, f"Error adding assignment: {str(e)}"

class GateTracker:
    def __init__(self, data_storage: DataStorage):
        self.data_storage = data_storage
        self.xp_calculator = XPCalculator()
    
    def start_gate_session(self, subject: str, topic: str) -> Tuple[str, datetime]:
        """Start a GATE study session"""
        session_id = f"gate_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        return session_id, start_time
    
    def end_gate_session(self, session_id: str, subject: str, topic: str,
                        questions_attempted: int, questions_correct: int,
                        start_time: datetime) -> Tuple[bool, str, int]:
        """End a GATE session and calculate results"""
        try:
            end_time = datetime.now()
            duration_minutes = int((end_time - start_time).total_seconds() / 60)
            accuracy_percentage = (questions_correct / questions_attempted * 100) if questions_attempted > 0 else 0
            
            xp_earned = self.xp_calculator.calculate_gate_xp(duration_minutes, accuracy_percentage, questions_attempted)
            
            session = GateSession(
                session_id=session_id,
                subject=subject,
                duration_minutes=duration_minutes,
                start_time=start_time,
                end_time=end_time,
                questions_attempted=questions_attempted,
                questions_correct=questions_correct,
                accuracy_percentage=accuracy_percentage,
                topic=topic,
                xp_earned=xp_earned
            )
            
            self.data_storage.add_gate_session(session)
            
            message = (f"GATE session completed: {duration_minutes} minutes, "
                      f"{accuracy_percentage:.1f}% accuracy. Earned {xp_earned} XP!")
            return True, message, xp_earned
            
        except Exception as e:
            return False, f"Error ending GATE session: {str(e)}", 0
    
    def get_gate_progress(self, days: int = 7) -> Dict:
        """Get GATE preparation progress"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        sessions = self.data_storage.get_gate_sessions(None, start_date, end_date)
        mock_tests = self.data_storage.get_mock_tests(start_date, end_date)
        
        total_hours = sum(session.duration_minutes for session in sessions) / 60
        total_xp = sum(session.xp_earned for session in sessions)
        
        subject_breakdown = {}
        for session in sessions:
            subject = session.subject
            if subject not in subject_breakdown:
                subject_breakdown[subject] = {
                    "hours": 0,
                    "sessions": 0,
                    "avg_accuracy": []
                }
            subject_breakdown[subject]["hours"] += session.duration_minutes / 60
            subject_breakdown[subject]["sessions"] += 1
            subject_breakdown[subject]["avg_accuracy"].append(session.accuracy_percentage)
        
        for subject in subject_breakdown:
            accuracies = subject_breakdown[subject]["avg_accuracy"]
            subject_breakdown[subject]["avg_accuracy"] = sum(accuracies) / len(accuracies) if accuracies else 0
        
        return {
            "total_hours": total_hours,
            "total_sessions": len(sessions),
            "total_xp": total_xp,
            "subject_breakdown": subject_breakdown,
            "mock_tests_taken": len(mock_tests),
            "avg_daily_hours": total_hours / days
        }

class XPCalculator:
    def calculate_study_xp(self, program: str, duration_minutes: int, session_type: str) -> int:
        """Calculate XP earned for study sessions"""
        base_xp = duration_minutes // 10  # 1 XP per 10 minutes
        
        # Bonus for different session types
        type_multipliers = {
            "Study": 1.0,
            "Assignment": 1.2,
            "Exam": 1.5,
            "Revision": 1.1
        }
        
        multiplier = type_multipliers.get(session_type, 1.0)
        total_xp = int(base_xp * multiplier)
        
        # Bonus for longer sessions
        if duration_minutes >= 120:  # 2+ hours
            total_xp += 10
        elif duration_minutes >= 60:  # 1+ hours
            total_xp += 5
        
        return total_xp
    
    def calculate_gate_xp(self, duration_minutes: int, accuracy: float, questions_attempted: int) -> int:
        """Calculate XP earned for GATE sessions"""
        base_xp = duration_minutes // 15  # 1 XP per 15 minutes
        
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
        
        # Questions attempted bonus
        questions_bonus = questions_attempted // 10
        
        total_xp = base_xp + accuracy_bonus + questions_bonus
        return total_xp

class WeeklyReportGenerator:
    def __init__(self, data_storage: DataStorage):
        self.data_storage = data_storage
    
    def generate_weekly_report(self, week_start: datetime) -> WeeklyReport:
        """Generate comprehensive weekly report"""
        week_end = week_start + timedelta(days=6)
        
        # Get all data for the week
        study_sessions = self.data_storage.get_study_sessions(None, week_start, week_end)
        gate_sessions = self.data_storage.get_gate_sessions(None, week_start, week_end)
        assignments = self.data_storage.get_assignments()
        mock_tests = self.data_storage.get_mock_tests(week_start, week_end)
        
        # Calculate metrics
        total_study_hours = sum(s.duration_minutes for s in study_sessions) / 60
        total_gate_hours = sum(s.duration_minutes for s in gate_sessions) / 60
        total_xp = sum(s.xp_earned for s in study_sessions) + sum(s.xp_earned for s in gate_sessions)
        
        # Program breakdown
        program_breakdown = {}
        for session in study_sessions:
            program = session.program
            if program not in program_breakdown:
                program_breakdown[program] = 0
            program_breakdown[program] += session.duration_minutes / 60
        
        # Assignment completion rate
        week_assignments = [a for a in assignments 
                          if week_start <= a.due_date <= week_end]
        completed_assignments = [a for a in week_assignments if a.status == "completed"]
        completion_rate = (len(completed_assignments) / len(week_assignments) * 100) if week_assignments else 0
        
        # GATE progress
        gate_progress = {
            "total_hours": total_gate_hours,
            "total_sessions": len(gate_sessions),
            "avg_accuracy": sum(s.accuracy_percentage for s in gate_sessions) / len(gate_sessions) if gate_sessions else 0,
            "mock_tests_taken": len(mock_tests)
        }
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            study_sessions, gate_sessions, assignments, completion_rate
        )
        
        return WeeklyReport(
            week_start=week_start,
            week_end=week_end,
            total_study_hours=total_study_hours,
            program_breakdown=program_breakdown,
            assignment_completion_rate=completion_rate,
            exam_preparation_status={},  # Will be implemented based on exam data
            gate_progress=gate_progress,
            xp_earned=total_xp,
            recommendations=recommendations
        )
    
    def _generate_recommendations(self, study_sessions, gate_sessions, assignments, completion_rate) -> List[str]:
        """Generate personalized recommendations based on data"""
        recommendations = []
        
        # Study time recommendations
        total_hours = sum(s.duration_minutes for s in study_sessions) / 60
        if total_hours < 20:  # Less than 20 hours per week
            recommendations.append("Consider increasing your weekly study time to meet your academic goals.")
        
        # Assignment completion recommendations
        if completion_rate < 80:
            recommendations.append("Focus on improving assignment completion rate. Consider better time management.")
        
        # GATE preparation recommendations
        gate_hours = sum(s.duration_minutes for s in gate_sessions) / 60
        if gate_hours < 5:  # Less than 5 hours of GATE prep per week
            recommendations.append("Increase GATE preparation time to meet the 5 hours/day target.")
        
        # Balance recommendations
        program_hours = {}
        for session in study_sessions:
            program = session.program
            if program not in program_hours:
                program_hours[program] = 0
            program_hours[program] += session.duration_minutes / 60
        
        if program_hours:
            max_hours = max(program_hours.values())
            min_hours = min(program_hours.values())
            if max_hours > min_hours * 2:
                recommendations.append("Try to balance study time more evenly across your degree programs.")
        
        if not recommendations:
            recommendations.append("Great progress! Keep up the consistent study habits.")
        
        return recommendations

class VoiceResponseTemplates:
    """Templates for voice responses with level and XP information"""
    
    @staticmethod
    def format_session_logged(program: str, duration: float, topic: str, xp_earned: int, total_xp: int, level: int) -> str:
        return f"Level {level} - {total_xp} XP: Logged {duration} hours for {program} - {topic}. Earned {xp_earned} XP!"
    
    @staticmethod
    def format_gate_session_complete(duration: int, accuracy: float, xp_earned: int, total_xp: int, level: int) -> str:
        return f"Level {level} - {total_xp} XP: GATE session complete! {duration} minutes, {accuracy:.1f}% accuracy. Earned {xp_earned} XP!"
    
    @staticmethod
    def format_progress_update(program: str, hours: float, sessions: int, total_xp: int, level: int) -> str:
        return f"Level {level} - {total_xp} XP: {program} progress - {hours:.1f} hours in {sessions} sessions this week."
    
    @staticmethod
    def format_weekly_report(total_hours: float, xp_earned: int, total_xp: int, level: int, recommendations: List[str]) -> str:
        response = f"Level {level} - {total_xp} XP: Weekly summary - {total_hours:.1f} study hours, {xp_earned} XP earned. "
        if recommendations:
            response += f"Recommendation: {recommendations[0]}"
        return response
    
    @staticmethod
    def format_assignment_added(title: str, program: str, days_until_due: int, total_xp: int, level: int) -> str:
        return f"Level {level} - {total_xp} XP: Added assignment '{title}' for {program}. Due in {days_until_due} days."

class TrackingSystem:
    """Main tracking system that integrates all components"""
    
    def __init__(self, base_path: str = "tracking_data"):
        self.data_storage = DataStorage(base_path)
        self.quad_tracker = QuadDegreeTracker(self.data_storage)
        self.gate_tracker = GateTracker(self.data_storage)
        self.report_generator = WeeklyReportGenerator(self.data_storage)
        self.voice_templates = VoiceResponseTemplates()
        self.active_gate_sessions = {}  # Store active GATE sessions
    
    def log_study_session(self, program: str, duration_hours: float, 
                         session_type: str, topic: str, notes: str = "") -> Tuple[bool, str, int]:
        """Log a study session"""
        return self.quad_tracker.log_study_session(program, duration_hours, session_type, topic, notes)
    
    def start_gate_session(self, subject: str, topic: str) -> str:
        """Start a GATE session and return session ID"""
        session_id, start_time = self.gate_tracker.start_gate_session(subject, topic)
        self.active_gate_sessions[session_id] = {
            "subject": subject,
            "topic": topic,
            "start_time": start_time
        }
        return session_id
    
    def end_gate_session(self, session_id: str, questions_attempted: int, 
                        questions_correct: int) -> Tuple[bool, str, int]:
        """End a GATE session"""
        if session_id not in self.active_gate_sessions:
            return False, "Session not found", 0
        
        session_data = self.active_gate_sessions[session_id]
        result = self.gate_tracker.end_gate_session(
            session_id, session_data["subject"], session_data["topic"],
            questions_attempted, questions_correct, session_data["start_time"]
        )
        
        if result[0]:
            del self.active_gate_sessions[session_id]
        
        return result
    
    def get_weekly_report(self) -> WeeklyReport:
        """Generate weekly report for the current week"""
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        
        return self.report_generator.generate_weekly_report(week_start)
    
    def get_program_summary(self, program: str, days: int = 7) -> Dict:
        """Get summary for a specific program"""
        return self.quad_tracker.get_program_progress(program, days)
    
    def get_gate_summary(self, days: int = 7) -> Dict:
        """Get GATE preparation summary"""
        return self.gate_tracker.get_gate_progress(days)

# ===== VOICE COMMAND PROCESSING =====

class VoiceCommandProcessor:
    """Process voice commands for tracking systems"""
    
    def __init__(self, tracking_system: TrackingSystem):
        self.tracking_system = tracking_system
        self.program_aliases = {
            "iit madras data science": "IIT Madras Data Science",
            "iit data science": "IIT Madras Data Science",
            "data science": "IIT Madras Data Science",
            "rgukt ece": "RGUKT ECE",
            "ece": "RGUKT ECE",
            "rgukt ai": "RGUKT AI",
            "ai": "RGUKT AI",
            "rgukt ml": "RGUKT ML",
            "ml": "RGUKT ML",
            "rgukt quantum": "RGUKT Quantum",
            "quantum": "RGUKT Quantum"
        }
        
        self.subject_aliases = {
            "technical": "Technical",
            "aptitude": "Aptitude",
            "math": "Mathematics",
            "mathematics": "Mathematics",
            "verbal": "Verbal"
        }
    
    def process_command(self, command: str) -> Tuple[str, Optional[Tuple[bool, str, int]]]:
        """Process voice command and return (response_type, result)"""
        command = command.lower().strip()
        
        # Quad-degree study session logging
        if "log" in command and any(alias in command for alias in self.program_aliases):
            return self._process_study_session_command(command)
        
        # GATE session commands
        elif "gate" in command:
            if "start" in command:
                return self._process_gate_start_command(command)
            elif "end" in command:
                return self._process_gate_end_command(command)
        
        # Progress queries
        elif "progress" in command or "summary" in command:
            return self._process_progress_command(command)
        
        # Weekly report
        elif "weekly" in command and "report" in command:
            return self._process_weekly_report_command()
        
        return "unknown", None
    
    def _process_study_session_command(self, command: str) -> Tuple[str, Optional[Tuple[bool, str, int]]]:
        """Process study session logging command"""
        # Extract program
        program = None
        for alias, full_name in self.program_aliases.items():
            if alias in command:
                program = full_name
                break
        
        if not program:
            return "error", (False, "Could not identify program", 0)
        
        # Extract duration (hours)
        import re
        duration_match = re.search(r'(\d+(?:\.\d+)?)\s*hour', command)
        if not duration_match:
            duration_match = re.search(r'(\d+(?:\.\d+)?)\s*hr', command)
        
        duration = float(duration_match.group(1)) if duration_match else 1.0
        
        # Extract topic (everything after the duration)
        topic = "General study"
        if duration_match:
            topic_start = duration_match.end()
            topic = command[topic_start:].strip()
            if not topic:
                topic = "General study"
        
        # Log the session
        result = self.tracking_system.log_study_session(program, duration, "Study", topic)
        return "study_session", result
    
    def _process_gate_start_command(self, command: str) -> Tuple[str, Optional[Tuple[bool, str, int]]]:
        """Process GATE session start command"""
        # Extract subject
        subject = "Technical"  # Default
        for alias, full_name in self.subject_aliases.items():
            if alias in command:
                subject = full_name
                break
        
        topic = "General GATE preparation"
        session_id = self.tracking_system.start_gate_session(subject, topic)
        
        return "gate_start", (True, f"Started GATE {subject} session. Session ID: {session_id}", 0)
    
    def _process_gate_end_command(self, command: str) -> Tuple[str, Optional[Tuple[bool, str, int]]]:
        """Process GATE session end command"""
        # This would need to be enhanced to track active sessions properly
        # For now, return a message indicating the command structure needed
        return "gate_end", (False, "Please provide session ID, questions attempted, and correct answers", 0)
    
    def _process_progress_command(self, command: str) -> Tuple[str, Optional[Tuple[bool, str, int]]]:
        """Process progress query command"""
        # Extract program if specified
        program = None
        for alias, full_name in self.program_aliases.items():
            if alias in command:
                program = full_name
                break
        
        if program:
            summary = self.tracking_system.get_program_summary(program)
            message = f"{program} progress: {summary['total_hours']:.1f} hours, {summary['total_sessions']} sessions this week"
            return "progress", (True, message, 0)
        else:
            # General progress
            gate_summary = self.tracking_system.get_gate_summary()
            message = f"GATE progress: {gate_summary['total_hours']:.1f} hours, {gate_summary['total_sessions']} sessions this week"
            return "progress", (True, message, 0)
    
    def _process_weekly_report_command(self) -> Tuple[str, Optional[Tuple[bool, str, int]]]:
        """Process weekly report command"""
        report = self.tracking_system.get_weekly_report()
        message = f"Weekly summary: {report.total_study_hours:.1f} study hours, {report.xp_earned} XP earned"
        if report.recommendations:
            message += f". {report.recommendations[0]}"
        
        return "weekly_report", (True, message, 0)

if __name__ == "__main__":
    # Test the tracking system
    tracking = TrackingSystem()
    processor = VoiceCommandProcessor(tracking)
    
    print("SOLAR AI Tracking System initialized!")
    print("Available commands:")
    print("- 'SOLAR, log 2 hours Quantum'")
    print("- 'SOLAR, start GATE session'")
    print("- 'SOLAR, show progress'")
    print("- 'SOLAR, weekly report'")