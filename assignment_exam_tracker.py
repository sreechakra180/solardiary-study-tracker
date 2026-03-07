# ===== QUAD-DEGREE ASSIGNMENT & EXAM TRACKER =====
# Comprehensive tracking for IIT Madras Data Science + RGUKT ECE/AI/ML/Quantum programs

import json
import os
import datetime
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class AssignmentType(Enum):
    QUIZ = "quiz"
    HOMEWORK = "homework"
    PROJECT = "project"
    LAB_ASSIGNMENT = "lab_assignment"
    CASE_STUDY = "case_study"
    RESEARCH_PAPER = "research_paper"
    PRESENTATION = "presentation"

class ExamType(Enum):
    MID_TERM = "mid_term"
    FINAL_EXAM = "final_exam"
    QUIZ = "quiz"
    PRACTICAL = "practical"
    VIVA = "viva"
    COMPREHENSIVE = "comprehensive"

class PriorityLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Status(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    GRADED = "graded"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

@dataclass
class Course:
    course_id: str
    course_name: str
    degree_program: str  # "IIT_Madras_DS", "RGUKT_ECE", "RGUKT_AI", "RGUKT_ML", "RGUKT_Quantum"
    semester: int
    credits: int
    instructor: str
    start_date: datetime
    end_date: datetime
    weekly_hours: int
    difficulty_level: str  # "beginner", "intermediate", "advanced"
    prerequisites: List[str]
    learning_objectives: List[str]

@dataclass
class Assignment:
    assignment_id: str
    course_id: str
    assignment_type: AssignmentType
    title: str
    description: str
    due_date: datetime
    priority: PriorityLevel
    max_marks: float
    weightage_percentage: float  # Weightage in overall course grade
    status: Status
    submission_date: Optional[datetime] = None
    marks_obtained: Optional[float] = None
    feedback: str = ""
    time_spent_hours: float = 0.0
    resources_used: List[str] = None
    collaboration_notes: str = ""
    submission_format: str = ""
    late_penalty_applied: float = 0.0
    resubmission_allowed: bool = False
    resubmission_deadline: Optional[datetime] = None
    
    def __post_init__(self):
        if self.resources_used is None:
            self.resources_used = []

@dataclass
class Exam:
    exam_id: str
    course_id: str
    exam_type: ExamType
    title: str
    description: str
    exam_date: datetime
    duration_minutes: int
    max_marks: float
    weightage_percentage: float
    syllabus_coverage: List[str]
    status: Status
    venue: str = ""
    seat_number: str = ""
    marks_obtained: Optional[float] = None
    percentage_score: Optional[float] = None
    grade: str = ""
    preparation_hours: float = 0.0
    study_materials_used: List[str] = None
    difficulty_perception: str = ""
    performance_notes: str = ""
    
    def __post_init__(self):
        if self.study_materials_used is None:
            self.study_materials_used = []

@dataclass
class StudyPlan:
    plan_id: str
    course_id: str
    assignment_id: Optional[str]
    exam_id: Optional[str]
    start_date: datetime
    end_date: datetime
    daily_hours_target: float
    total_hours_planned: float
    topics_to_cover: List[str]
    study_materials: List[str]
    progress_percentage: float = 0.0
    completed: bool = False

@dataclass
class PerformanceMetrics:
    course_id: str
    total_assignments: int
    completed_assignments: int
    average_assignment_score: float
    total_exams: int
    average_exam_score: float
    overall_grade: str
    gpa: float
    class_rank: Optional[int] = None
    improvement_rate: float = 0.0
    consistency_score: float = 0.0

class CourseManager:
    """Manage courses across different degree programs"""
    
    def __init__(self, data_storage_path: str = "tracking_data"):
        self.data_storage_path = data_storage_path
        self.courses_file = os.path.join(data_storage_path, "courses.json")
        os.makedirs(data_storage_path, exist_ok=True)
        self.initialize_courses()
    
    def initialize_courses(self):
        """Initialize with sample courses for different programs"""
        if not os.path.exists(self.courses_file):
            sample_courses = [
                # IIT Madras Data Science Courses
                asdict(Course(
                    course_id="IIT_DS_101",
                    course_name="Foundations of Data Science",
                    degree_program="IIT_Madras_DS",
                    semester=1,
                    credits=4,
                    instructor="Dr. Rajesh Kumar",
                    start_date=datetime(2024, 1, 15),
                    end_date=datetime(2024, 5, 15),
                    weekly_hours=4,
                    difficulty_level="beginner",
                    prerequisites=[],
                    learning_objectives=["Understand data science fundamentals", "Python programming basics", "Statistical concepts"]
                )),
                asdict(Course(
                    course_id="IIT_DS_201",
                    course_name="Machine Learning Algorithms",
                    degree_program="IIT_Madras_DS",
                    semester=2,
                    credits=4,
                    instructor="Dr. Priya Sharma",
                    start_date=datetime(2024, 8, 1),
                    end_date=datetime(2024, 12, 1),
                    weekly_hours=5,
                    difficulty_level="intermediate",
                    prerequisites=["IIT_DS_101", "Mathematics"],
                    learning_objectives=["Supervised learning", "Unsupervised learning", "Model evaluation"]
                )),
                # RGUKT ECE Courses
                asdict(Course(
                    course_id="RGUKT_ECE_101",
                    course_name="Digital Electronics",
                    degree_program="RGUKT_ECE",
                    semester=1,
                    credits=3,
                    instructor="Prof. Srinivas Rao",
                    start_date=datetime(2024, 1, 15),
                    end_date=datetime(2024, 5, 15),
                    weekly_hours=3,
                    difficulty_level="intermediate",
                    prerequisites=["Basic Electronics"],
                    learning_objectives=["Logic gates", "Combinational circuits", "Sequential circuits"]
                )),
                # RGUKT AI Courses
                asdict(Course(
                    course_id="RGUKT_AI_301",
                    course_name="Deep Learning and Neural Networks",
                    degree_program="RGUKT_AI",
                    semester=3,
                    credits=4,
                    instructor="Dr. Anjali Patel",
                    start_date=datetime(2024, 1, 15),
                    end_date=datetime(2024, 5, 15),
                    weekly_hours=5,
                    difficulty_level="advanced",
                    prerequisites=["Machine Learning", "Linear Algebra"],
                    learning_objectives=["Neural network architectures", "Backpropagation", "CNNs and RNNs"]
                )),
                # RGUKT ML Courses
                asdict(Course(
                    course_id="RGUKT_ML_201",
                    course_name="Advanced Machine Learning",
                    degree_program="RGUKT_ML",
                    semester=2,
                    credits=4,
                    instructor="Dr. Vikram Singh",
                    start_date=datetime(2024, 8, 1),
                    end_date=datetime(2024, 12, 1),
                    weekly_hours=4,
                    difficulty_level="advanced",
                    prerequisites=["Machine Learning Fundamentals"],
                    learning_objectives=["Ensemble methods", "Reinforcement learning", "Transfer learning"]
                )),
                # RGUKT Quantum Courses
                asdict(Course(
                    course_id="RGUKT_QUANTUM_401",
                    course_name="Quantum Computing Fundamentals",
                    degree_program="RGUKT_Quantum",
                    semester=4,
                    credits=4,
                    instructor="Dr. Arun Kumar",
                    start_date=datetime(2024, 1, 15),
                    end_date=datetime(2024, 5, 15),
                    weekly_hours=4,
                    difficulty_level="advanced",
                    prerequisites=["Linear Algebra", "Quantum Mechanics"],
                    learning_objectives=["Qubits and quantum gates", "Quantum algorithms", "Quantum error correction"]
                ))
            ]
            
            with open(self.courses_file, 'w') as f:
                json.dump(sample_courses, f, indent=2, default=str)
    
    def get_courses_by_degree(self, degree_program: str) -> List[Course]:
        """Get all courses for a specific degree program"""
        
        courses = self.load_courses()
        return [Course(**course) for course in courses 
                if course["degree_program"] == degree_program]
    
    def get_current_semester_courses(self, degree_program: str) -> List[Course]:
        """Get current semester courses based on date"""
        
        courses = self.get_courses_by_degree(degree_program)
        current_date = datetime.now()
        
        return [course for course in courses 
                if course.start_date <= current_date <= course.end_date]
    
    def load_courses(self) -> List[Dict]:
        """Load courses from file"""
        try:
            with open(self.courses_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_courses(self, courses: List[Dict]):
        """Save courses to file"""
        with open(self.courses_file, 'w') as f:
            json.dump(courses, f, indent=2, default=str)

class AssignmentExamTracker:
    """Comprehensive assignment and exam tracking system"""
    
    def __init__(self, data_storage_path: str = "tracking_data"):
        self.data_storage_path = data_storage_path
        self.assignments_file = os.path.join(data_storage_path, "assignments.json")
        self.exams_file = os.path.join(data_storage_path, "exams.json")
        self.study_plans_file = os.path.join(data_storage_path, "study_plans.json")
        self.performance_metrics_file = os.path.join(data_storage_path, "performance_metrics.json")
        
        self.course_manager = CourseManager(data_storage_path)
        self.initialize_files()
    
    def initialize_files(self):
        """Initialize data files"""
        files = [self.assignments_file, self.exams_file, self.study_plans_file, self.performance_metrics_file]
        for file_path in files:
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    json.dump([], f)
    
    def create_assignment(self, course_id: str, assignment_type: AssignmentType, title: str,
                         description: str, due_date: datetime, priority: PriorityLevel,
                         max_marks: float, weightage_percentage: float) -> str:
        """Create a new assignment"""
        
        assignment_id = f"assign_{uuid.uuid4().hex[:8]}"
        
        assignment = Assignment(
            assignment_id=assignment_id,
            course_id=course_id,
            assignment_type=assignment_type,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority,
            max_marks=max_marks,
            weightage_percentage=weightage_percentage,
            status=Status.PENDING
        )
        
        assignments = self.load_assignments()
        assignments.append(asdict(assignment))
        self.save_assignments(assignments)
        
        return assignment_id
    
    def create_exam(self, course_id: str, exam_type: ExamType, title: str,
                     description: str, exam_date: datetime, duration_minutes: int,
                     max_marks: float, weightage_percentage: float,
                     syllabus_coverage: List[str], venue: str = "") -> str:
        """Create a new exam"""
        
        exam_id = f"exam_{uuid.uuid4().hex[:8]}"
        
        exam = Exam(
            exam_id=exam_id,
            course_id=course_id,
            exam_type=exam_type,
            title=title,
            description=description,
            exam_date=exam_date,
            duration_minutes=duration_minutes,
            max_marks=max_marks,
            weightage_percentage=weightage_percentage,
            syllabus_coverage=syllabus_coverage,
            status=Status.PENDING,
            venue=venue
        )
        
        exams = self.load_exams()
        exams.append(asdict(exam))
        self.save_exams(exams)
        
        return exam_id
    
    def get_upcoming_assignments(self, days_ahead: int = 7, course_id: str = None) -> List[Assignment]:
        """Get upcoming assignments"""
        
        assignments = self.load_assignments()
        upcoming = []
        current_date = datetime.now()
        end_date = current_date + timedelta(days=days_ahead)
        
        for assignment_data in assignments:
            due_date = datetime.fromisoformat(assignment_data["due_date"])
            
            if (current_date <= due_date <= end_date and 
                assignment_data["status"] in ["pending", "in_progress"]):
                
                if course_id is None or assignment_data["course_id"] == course_id:
                    assignment = Assignment(**assignment_data)
                    upcoming.append(assignment)
        
        return sorted(upcoming, key=lambda x: x.due_date)
    
    def get_upcoming_exams(self, days_ahead: int = 14, course_id: str = None) -> List[Exam]:
        """Get upcoming exams"""
        
        exams = self.load_exams()
        upcoming = []
        current_date = datetime.now()
        end_date = current_date + timedelta(days=days_ahead)
        
        for exam_data in exams:
            exam_date = datetime.fromisoformat(exam_data["exam_date"])
            
            if (current_date <= exam_date <= end_date and 
                exam_data["status"] in ["pending", "in_progress"]):
                
                if course_id is None or exam_data["course_id"] == course_id:
                    exam = Exam(**exam_data)
                    upcoming.append(exam)
        
        return sorted(upcoming, key=lambda x: x.exam_date)
    
    def update_assignment_status(self, assignment_id: str, status: Status,
                               submission_date: datetime = None, marks_obtained: float = None,
                               feedback: str = "", time_spent_hours: float = None):
        """Update assignment status and details"""
        
        assignments = self.load_assignments()
        
        for assignment_data in assignments:
            if assignment_data["assignment_id"] == assignment_id:
                assignment_data["status"] = status.value
                
                if submission_date:
                    assignment_data["submission_date"] = submission_date.isoformat()
                
                if marks_obtained is not None:
                    assignment_data["marks_obtained"] = marks_obtained
                
                if feedback:
                    assignment_data["feedback"] = feedback
                
                if time_spent_hours is not None:
                    assignment_data["time_spent_hours"] = time_spent_hours
                
                break
        
        self.save_assignments(assignments)
    
    def update_exam_status(self, exam_id: str, status: Status, marks_obtained: float = None,
                          percentage_score: float = None, grade: str = "",
                          preparation_hours: float = None):
        """Update exam status and results"""
        
        exams = self.load_exams()
        
        for exam_data in exams:
            if exam_data["exam_id"] == exam_id:
                exam_data["status"] = status.value
                
                if marks_obtained is not None:
                    exam_data["marks_obtained"] = marks_obtained
                
                if percentage_score is not None:
                    exam_data["percentage_score"] = percentage_score
                
                if grade:
                    exam_data["grade"] = grade
                
                if preparation_hours is not None:
                    exam_data["preparation_hours"] = preparation_hours
                
                break
        
        self.save_exams(exams)
    
    def get_overdue_items(self) -> Tuple[List[Assignment], List[Exam]]:
        """Get overdue assignments and exams"""
        
        current_date = datetime.now()
        overdue_assignments = []
        overdue_exams = []
        
        # Check assignments
        assignments = self.load_assignments()
        for assignment_data in assignments:
            due_date = datetime.fromisoformat(assignment_data["due_date"])
            
            if (due_date < current_date and 
                assignment_data["status"] in ["pending", "in_progress"]):
                
                assignment = Assignment(**assignment_data)
                overdue_assignments.append(assignment)
        
        # Check exams
        exams = self.load_exams()
        for exam_data in exams:
            exam_date = datetime.fromisoformat(exam_data["exam_date"])
            
            if (exam_date < current_date and 
                exam_data["status"] in ["pending", "in_progress"]):
                
                exam = Exam(**exam_data)
                overdue_exams.append(exam)
        
        return overdue_assignments, overdue_exams
    
    def calculate_course_grade(self, course_id: str) -> Dict:
        """Calculate current grade for a course"""
        
        assignments = self.load_assignments()
        exams = self.load_exams()
        
        course_assignments = [a for a in assignments if a["course_id"] == course_id and a["status"] == "graded"]
        course_exams = [e for e in exams if e["course_id"] == course_id and e["status"] == "graded"]
        
        total_weighted_score = 0.0
        total_weightage = 0.0
        
        # Calculate weighted score from assignments
        for assignment_data in course_assignments:
            if assignment_data["marks_obtained"] is not None:
                score_percentage = (assignment_data["marks_obtained"] / assignment_data["max_marks"]) * 100
                total_weighted_score += score_percentage * (assignment_data["weightage_percentage"] / 100)
                total_weightage += assignment_data["weightage_percentage"]
        
        # Calculate weighted score from exams
        for exam_data in course_exams:
            if exam_data["percentage_score"] is not None:
                total_weighted_score += exam_data["percentage_score"] * (exam_data["weightage_percentage"] / 100)
                total_weightage += exam_data["weightage_percentage"]
        
        current_grade = (total_weighted_score / total_weightage * 100) if total_weightage > 0 else 0.0
        
        # Convert to letter grade
        letter_grade = self.convert_percentage_to_grade(current_grade)
        
        return {
            "course_id": course_id,
            "current_percentage": current_grade,
            "letter_grade": letter_grade,
            "total_weightage_completed": total_weightage,
            "assignments_completed": len(course_assignments),
            "exams_completed": len(course_exams),
            "remaining_weightage": 100 - total_weightage
        }
    
    def convert_percentage_to_grade(self, percentage: float) -> str:
        """Convert percentage to letter grade"""
        
        if percentage >= 90:
            return "A+"
        elif percentage >= 85:
            return "A"
        elif percentage >= 80:
            return "A-"
        elif percentage >= 75:
            return "B+"
        elif percentage >= 70:
            return "B"
        elif percentage >= 65:
            return "B-"
        elif percentage >= 60:
            return "C+"
        elif percentage >= 55:
            return "C"
        elif percentage >= 50:
            return "C-"
        else:
            return "F"
    
    def generate_weekly_report(self, degree_program: str = None) -> Dict:
        """Generate comprehensive weekly report"""
        
        current_date = datetime.now()
        week_start = current_date - timedelta(days=current_date.weekday())
        week_end = week_start + timedelta(days=6)
        
        assignments = self.load_assignments()
        exams = self.load_exams()
        
        # Filter by degree program if specified
        if degree_program:
            courses = self.course_manager.get_courses_by_degree(degree_program)
            course_ids = [course.course_id for course in courses]
            assignments = [a for a in assignments if a["course_id"] in course_ids]
            exams = [e for e in exams if e["course_id"] in course_ids]
        
        # Weekly statistics
        weekly_assignments = []
        weekly_exams = []
        
        for assignment_data in assignments:
            due_date = datetime.fromisoformat(assignment_data["due_date"])
            if week_start <= due_date <= week_end:
                weekly_assignments.append(assignment_data)
        
        for exam_data in exams:
            exam_date = datetime.fromisoformat(exam_data["exam_date"])
            if week_start <= exam_date <= week_end:
                weekly_exams.append(exam_data)
        
        # Performance metrics
        completed_assignments = [a for a in assignments if a["status"] == "graded"]
        completed_exams = [e for e in exams if e["status"] == "graded"]
        
        avg_assignment_score = 0.0
        if completed_assignments:
            total_score = sum(a["marks_obtained"] for a in completed_assignments if a["marks_obtained"])
            total_max = sum(a["max_marks"] for a in completed_assignments)
            avg_assignment_score = (total_score / total_max * 100) if total_max > 0 else 0
        
        avg_exam_score = 0.0
        if completed_exams:
            total_percentage = sum(e["percentage_score"] for e in completed_exams if e["percentage_score"])
            avg_exam_score = total_percentage / len([e for e in completed_exams if e["percentage_score"]])
        
        # Overdue items
        overdue_assignments, overdue_exams = self.get_overdue_items()
        
        return {
            "report_period": f"{week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}",
            "degree_program": degree_program or "All Programs",
            "weekly_summary": {
                "assignments_due": len(weekly_assignments),
                "exams_scheduled": len(weekly_exams),
                "assignments_completed": len([a for a in weekly_assignments if a["status"] == "submitted"]),
                "exams_completed": len([e for e in weekly_exams if e["status"] == "graded"])
            },
            "overall_performance": {
                "average_assignment_score": avg_assignment_score,
                "average_exam_score": avg_exam_score,
                "total_assignments_completed": len(completed_assignments),
                "total_exams_completed": len(completed_exams)
            },
            "pending_items": {
                "pending_assignments": len([a for a in assignments if a["status"] in ["pending", "in_progress"]]),
                "pending_exams": len([e for e in exams if e["status"] in ["pending", "in_progress"]]),
                "overdue_assignments": len(overdue_assignments),
                "overdue_exams": len(overdue_exams)
            },
            "recommendations": self.generate_weekly_recommendations(weekly_assignments, weekly_exams)
        }
    
    def generate_weekly_recommendations(self, weekly_assignments: List[Dict], 
                                       weekly_exams: List[Dict]) -> List[str]:
        """Generate recommendations based on weekly data"""
        
        recommendations = []
        
        # High workload warning
        if len(weekly_assignments) > 3:
            recommendations.append("High assignment load this week - prioritize by deadline and weightage")
        
        if len(weekly_exams) > 2:
            recommendations.append("Multiple exams this week - create detailed study schedule")
        
        # Priority-based recommendations
        high_priority_assignments = [a for a in weekly_assignments if a["priority"] == "critical"]
        if high_priority_assignments:
            recommendations.append(f"Focus on {len(high_priority_assignments)} critical priority assignments first")
        
        # Time management
        current_date = datetime.now()
        urgent_assignments = [a for a in weekly_assignments 
                               if datetime.fromisoformat(a["due_date"]) <= current_date + timedelta(days=2)]
        if urgent_assignments:
            recommendations.append(f"Complete {len(urgent_assignments)} urgent assignments due within 2 days")
        
        # Balance recommendation
        if len(weekly_assignments) > 0 and len(weekly_exams) > 0:
            recommendations.append("Balance assignment work with exam preparation - allocate specific time blocks")
        
        if not recommendations:
            recommendations.append("Good planning! Maintain consistent study habits")
        
        return recommendations
    
    def load_assignments(self) -> List[Dict]:
        """Load assignments from file"""
        try:
            with open(self.assignments_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_assignments(self, assignments: List[Dict]):
        """Save assignments to file"""
        with open(self.assignments_file, 'w') as f:
            json.dump(assignments, f, indent=2, default=str)
    
    def load_exams(self) -> List[Dict]:
        """Load exams from file"""
        try:
            with open(self.exams_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_exams(self, exams: List[Dict]):
        """Save exams to file"""
        with open(self.exams_file, 'w') as f:
            json.dump(exams, f, indent=2, default=str)

class AssignmentExamVoiceCommands:
    """Voice command processing for assignments and exams"""
    
    def __init__(self, tracker: AssignmentExamTracker):
        self.tracker = tracker
    
    def process_command(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process voice command and return (response_type, data)"""
        
        command = command.lower().strip()
        
        # Show upcoming assignments
        if ("upcoming" in command or "due" in command) and "assignment" in command:
            return self.process_upcoming_assignments(command)
        
        # Show upcoming exams
        elif ("upcoming" in command or "next" in command) and "exam" in command:
            return self.process_upcoming_exams(command)
        
        # Create assignment
        elif "create" in command and "assignment" in command:
            return self.process_create_assignment(command)
        
        # Create exam
        elif "schedule" in command and "exam" in command:
            return self.process_create_exam(command)
        
        # Update assignment status
        elif "complete" in command and "assignment" in command:
            return self.process_complete_assignment(command)
        
        # Update exam status
        elif "complete" in command and "exam" in command:
            return self.process_complete_exam(command)
        
        # Show overdue items
        elif "overdue" in command:
            return self.process_overdue_items(command)
        
        # Weekly report
        elif "weekly" in command and "report" in command:
            return self.process_weekly_report(command)
        
        return "unknown", None
    
    def process_upcoming_assignments(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process upcoming assignments command"""
        
        # Extract degree program
        degree_programs = {
            "iit madras": "IIT_Madras_DS",
            "iit": "IIT_Madras_DS",
            "data science": "IIT_Madras_DS",
            "ece": "RGUKT_ECE",
            "ai": "RGUKT_AI",
            "ml": "RGUKT_ML",
            "quantum": "RGUKT_Quantum"
        }
        
        degree_filter = None
        for keyword, program in degree_programs.items():
            if keyword in command:
                degree_filter = program
                break
        
        # Extract days
        import re
        days_match = re.search(r'(\d+)\s*day', command)
        days_ahead = int(days_match.group(1)) if days_match else 7
        
        upcoming = self.tracker.get_upcoming_assignments(days_ahead, course_id=None)
        
        if degree_filter:
            courses = self.tracker.course_manager.get_courses_by_degree(degree_filter)
            course_ids = [course.course_id for course in courses]
            upcoming = [a for a in upcoming if a.course_id in course_ids]
        
        if upcoming:
            message = f"You have {len(upcoming)} upcoming assignments: "
            for assignment in upcoming[:3]:  # Show first 3
                course = self.tracker.course_manager.get_courses_by_degree("")[0]  # Simplified
                message += f"{assignment.title} due {assignment.due_date.strftime('%Y-%m-%d')}, "
            message = message.rstrip(", ")
        else:
            message = "No upcoming assignments found"
        
        return "upcoming_assignments", {
            "count": len(upcoming),
            "assignments": upcoming,
            "message": message
        }
    
    def process_upcoming_exams(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process upcoming exams command"""
        
        # Extract days
        import re
        days_match = re.search(r'(\d+)\s*day', command)
        days_ahead = int(days_match.group(1)) if days_match else 14
        
        upcoming = self.tracker.get_upcoming_exams(days_ahead)
        
        if upcoming:
            message = f"You have {len(upcoming)} upcoming exams: "
            for exam in upcoming[:3]:  # Show first 3
                message += f"{exam.title} on {exam.exam_date.strftime('%Y-%m-%d')}, "
            message = message.rstrip(", ")
        else:
            message = "No upcoming exams scheduled"
        
        return "upcoming_exams", {
            "count": len(upcoming),
            "exams": upcoming,
            "message": message
        }
    
    def process_create_assignment(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process create assignment command"""
        
        # Extract assignment details (simplified NLP)
        import re
        
        # Extract title (first quoted text)
        title_match = re.search(r'"([^"]+)"', command)
        title = title_match.group(1) if title_match else "New Assignment"
        
        # Extract due date
        days_match = re.search(r'due\s+(\d+)\s*day', command)
        days_ahead = int(days_match.group(1)) if days_match else 7
        due_date = datetime.now() + timedelta(days=days_ahead)
        
        # Extract course (simplified)
        course_id = "IIT_DS_101"  # Default course
        
        assignment_id = self.tracker.create_assignment(
            course_id=course_id,
            assignment_type=AssignmentType.HOMEWORK,
            title=title,
            description=f"Assignment created via voice: {title}",
            due_date=due_date,
            priority=PriorityLevel.MEDIUM,
            max_marks=100.0,
            weightage_percentage=10.0
        )
        
        return "assignment_created", {
            "assignment_id": assignment_id,
            "title": title,
            "due_date": due_date,
            "message": f"Assignment '{title}' created with due date {due_date.strftime('%Y-%m-%d')}"
        }
    
    def process_complete_assignment(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process complete assignment command"""
        
        # Extract score
        import re
        score_match = re.search(r'(\d+)%', command)
        score = float(score_match.group(1)) if score_match else 100.0
        
        # Get most recent pending assignment
        pending = self.tracker.get_upcoming_assignments(days_ahead=30)
        pending = [a for a in pending if a.status in [Status.PENDING, Status.IN_PROGRESS]]
        
        if pending:
            assignment = pending[0]
            marks_obtained = (score / 100) * assignment.max_marks
            
            self.tracker.update_assignment_status(
                assignment_id=assignment.assignment_id,
                status=Status.SUBMITTED,
                submission_date=datetime.now(),
                marks_obtained=marks_obtained
            )
            
            return "assignment_completed", {
                "assignment_id": assignment.assignment_id,
                "score": score,
                "message": f"Assignment '{assignment.title}' completed with {score}%"
            }
        
        return "error", {
            "message": "No pending assignment found to complete"
        }
    
    def process_weekly_report(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process weekly report command"""
        
        # Extract degree program
        degree_programs = {
            "iit madras": "IIT_Madras_DS",
            "iit": "IIT_Madras_DS",
            "data science": "IIT_Madras_DS",
            "ece": "RGUKT_ECE",
            "ai": "RGUKT_AI",
            "ml": "RGUKT_ML",
            "quantum": "RGUKT_Quantum"
        }
        
        degree_filter = None
        for keyword, program in degree_programs.items():
            if keyword in command:
                degree_filter = program
                break
        
        report = self.tracker.generate_weekly_report(degree_filter)
        
        message = f"Weekly report for {report['degree_program']}: "
        message += f"{report['weekly_summary']['assignments_due']} assignments due, "
        message += f"{report['weekly_summary']['exams_scheduled']} exams scheduled. "
        message += f"{report['pending_items']['overdue_assignments']} overdue items"
        
        return "weekly_report", {
            "report": report,
            "message": message
        }

if __name__ == "__main__":
    # Test the assignment and exam tracker
    tracker = AssignmentExamTracker()
    voice_commands = AssignmentExamVoiceCommands(tracker)
    
    print("Quad-Degree Assignment & Exam Tracker initialized!")
    print("Available voice commands:")
    print("- 'Show upcoming assignments for IIT Madras'")
    print("- 'Show upcoming exams for next 7 days'")
    print("- 'Create assignment \"ML Project\" due in 5 days'")
    print("- 'Complete assignment with 85%'")
    print("- 'Show weekly report for AI program'")
    
    # Create sample assignments
    assignment_id1 = tracker.create_assignment(
        course_id="IIT_DS_101",
        assignment_type=AssignmentType.HOMEWORK,
        title="Python Programming Assignment 1",
        description="Basic Python programming exercises",
        due_date=datetime.now() + timedelta(days=3),
        priority=PriorityLevel.MEDIUM,
        max_marks=100.0,
        weightage_percentage=15.0
    )
    
    assignment_id2 = tracker.create_assignment(
        course_id="IIT_DS_201",
        assignment_type=AssignmentType.PROJECT,
        title="Machine Learning Project",
        description="Implement a classification algorithm",
        due_date=datetime.now() + timedelta(days=7),
        priority=PriorityLevel.HIGH,
        max_marks=100.0,
        weightage_percentage=25.0
    )
    
    # Create sample exam
    exam_id = tracker.create_exam(
        course_id="IIT_DS_101",
        exam_type=ExamType.MID_TERM,
        title="Mid-term Examination",
        description="Mid-term exam covering first half of course",
        exam_date=datetime.now() + timedelta(days=10),
        duration_minutes=120,
        max_marks=100.0,
        weightage_percentage=30.0,
        syllabus_coverage=["Python basics", "Data structures", "Functions"],
        venue="Main Auditorium"
    )
    
    print(f"\nCreated sample assignments and exam:")
    print(f"- Assignment 1: {assignment_id1}")
    print(f"- Assignment 2: {assignment_id2}")
    print(f"- Exam: {exam_id}")
    
    # Show upcoming items
    upcoming_assignments = tracker.get_upcoming_assignments(days_ahead=7)
    upcoming_exams = tracker.get_upcoming_exams(days_ahead=14)
    
    print(f"\nUpcoming assignments: {len(upcoming_assignments)}")
    for assignment in upcoming_assignments:
        print(f"- {assignment.title} due {assignment.due_date.strftime('%Y-%m-%d')}")
    
    print(f"\nUpcoming exams: {len(upcoming_exams)}")
    for exam in upcoming_exams:
        print(f"- {exam.title} on {exam.exam_date.strftime('%Y-%m-%d')}")
    
    # Generate weekly report
    report = tracker.generate_weekly_report()
    print(f"\nWeekly Report Summary:")
    print(f"- Assignments due this week: {report['weekly_summary']['assignments_due']}")
    print(f"- Exams scheduled this week: {report['weekly_summary']['exams_scheduled']}")
    print(f"- Pending assignments: {report['pending_items']['pending_assignments']}")
    print(f"- Pending exams: {report['pending_items']['pending_exams']}")
    
    print(f"\nRecommendations: {len(report['recommendations'])}")
    for rec in report['recommendations']:
        print(f"- {rec}")