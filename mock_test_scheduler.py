# ===== GATE MOCK TEST SCHEDULER =====
# Automated scheduling and tracking for GATE mock tests

import json
import os
import datetime
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import asdict, dataclass
import random

@dataclass
class MockTestSchedule:
    test_id: str
    scheduled_date: datetime
    subject: str
    topics: List[str]
    duration_minutes: int
    total_questions: int
    difficulty_level: str  # "easy", "medium", "hard", "mixed"
    status: str  # "scheduled", "completed", "missed"
    completed_date: Optional[datetime] = None
    score: Optional[float] = None
    accuracy_percentage: Optional[float] = None
    time_taken_minutes: Optional[int] = None
    notes: str = ""

@dataclass
class TopicWeight:
    topic: str
    weight: float  # 0.0 to 1.0
    difficulty_distribution: Dict[str, float]  # easy, medium, hard percentages

@dataclass
class StudyPlan:
    plan_id: str
    start_date: datetime
    end_date: datetime
    target_score: float
    weekly_test_frequency: int
    subjects: List[str]
    current_level: str  # "beginner", "intermediate", "advanced"
    total_tests_scheduled: int
    tests_completed: int

class MockTestGenerator:
    """Generate mock tests based on study plan and progress"""
    
    def __init__(self):
        self.question_bank = self.load_question_bank()
        self.topic_weights = self.initialize_topic_weights()
    
    def load_question_bank(self) -> Dict[str, List[Dict]]:
        """Load question bank (in real implementation, this would be from a database)"""
        return {
            "Technical": {
                "Engineering Mathematics": [
                    {"question": "Calculus problem 1", "difficulty": "easy", "marks": 1},
                    {"question": "Linear Algebra problem 1", "difficulty": "medium", "marks": 2},
                    {"question": "Differential Equations", "difficulty": "hard", "marks": 2}
                ],
                "Digital Logic": [
                    {"question": "Boolean Algebra", "difficulty": "easy", "marks": 1},
                    {"question": "K-map simplification", "difficulty": "medium", "marks": 2},
                    {"question": "Sequential circuits", "difficulty": "hard", "marks": 2}
                ],
                "Computer Organization": [
                    {"question": "Memory hierarchy", "difficulty": "easy", "marks": 1},
                    {"question": "Pipeline hazards", "difficulty": "medium", "marks": 2},
                    {"question": "Cache mapping", "difficulty": "hard", "marks": 2}
                ],
                "Algorithms": [
                    {"question": "Time complexity", "difficulty": "easy", "marks": 1},
                    {"question": "Dynamic programming", "difficulty": "medium", "marks": 2},
                    {"question": "Graph algorithms", "difficulty": "hard", "marks": 2}
                ],
                "Data Structures": [
                    {"question": "Array operations", "difficulty": "easy", "marks": 1},
                    {"question": "Tree traversal", "difficulty": "medium", "marks": 2},
                    {"question": "AVL tree rotations", "difficulty": "hard", "marks": 2}
                ],
                "Theory of Computation": [
                    {"question": "Regular expressions", "difficulty": "easy", "marks": 1},
                    {"question": "DFA/NFA", "difficulty": "medium", "marks": 2},
                    {"question": "Turing machines", "difficulty": "hard", "marks": 2}
                ],
                "Compiler Design": [
                    {"question": "Lexical analysis", "difficulty": "easy", "marks": 1},
                    {"question": "Parsing techniques", "difficulty": "medium", "marks": 2},
                    {"question": "Code optimization", "difficulty": "hard", "marks": 2}
                ],
                "Operating System": [
                    {"question": "Process scheduling", "difficulty": "easy", "marks": 1},
                    {"question": "Memory management", "difficulty": "medium", "marks": 2},
                    {"question": "Deadlock handling", "difficulty": "hard", "marks": 2}
                ],
                "Databases": [
                    {"question": "SQL queries", "difficulty": "easy", "marks": 1},
                    {"question": "Normalization", "difficulty": "medium", "marks": 2},
                    {"question": "Transaction management", "difficulty": "hard", "marks": 2}
                ],
                "Computer Networks": [
                    {"question": "OSI layers", "difficulty": "easy", "marks": 1},
                    {"question": "Routing protocols", "difficulty": "medium", "marks": 2},
                    {"question": "TCP congestion control", "difficulty": "hard", "marks": 2}
                ]
            },
            "Aptitude": {
                "Quantitative": [
                    {"question": "Basic arithmetic", "difficulty": "easy", "marks": 1},
                    {"question": "Percentage problems", "difficulty": "medium", "marks": 2},
                    {"question": "Complex probability", "difficulty": "hard", "marks": 2}
                ],
                "Verbal": [
                    {"question": "Synonyms", "difficulty": "easy", "marks": 1},
                    {"question": "Reading comprehension", "difficulty": "medium", "marks": 2},
                    {"question": "Critical reasoning", "difficulty": "hard", "marks": 2}
                ],
                "Analytical": [
                    {"question": "Pattern recognition", "difficulty": "easy", "marks": 1},
                    {"question": "Logical sequences", "difficulty": "medium", "marks": 2},
                    {"question": "Complex puzzles", "difficulty": "hard", "marks": 2}
                ]
            }
        }
    
    def initialize_topic_weights(self) -> Dict[str, TopicWeight]:
        """Initialize topic weights based on GATE importance"""
        return {
            "Engineering Mathematics": TopicWeight(
                topic="Engineering Mathematics",
                weight=0.15,
                difficulty_distribution={"easy": 0.3, "medium": 0.5, "hard": 0.2}
            ),
            "Digital Logic": TopicWeight(
                topic="Digital Logic",
                weight=0.08,
                difficulty_distribution={"easy": 0.4, "medium": 0.4, "hard": 0.2}
            ),
            "Computer Organization": TopicWeight(
                topic="Computer Organization",
                weight=0.10,
                difficulty_distribution={"easy": 0.3, "medium": 0.5, "hard": 0.2}
            ),
            "Algorithms": TopicWeight(
                topic="Algorithms",
                weight=0.15,
                difficulty_distribution={"easy": 0.2, "medium": 0.5, "hard": 0.3}
            ),
            "Data Structures": TopicWeight(
                topic="Data Structures",
                weight=0.12,
                difficulty_distribution={"easy": 0.3, "medium": 0.4, "hard": 0.3}
            ),
            "Theory of Computation": TopicWeight(
                topic="Theory of Computation",
                weight=0.08,
                difficulty_distribution={"easy": 0.3, "medium": 0.4, "hard": 0.3}
            ),
            "Compiler Design": TopicWeight(
                topic="Compiler Design",
                weight=0.06,
                difficulty_distribution={"easy": 0.4, "medium": 0.4, "hard": 0.2}
            ),
            "Operating System": TopicWeight(
                topic="Operating System",
                weight=0.10,
                difficulty_distribution={"easy": 0.3, "medium": 0.5, "hard": 0.2}
            ),
            "Databases": TopicWeight(
                topic="Databases",
                weight=0.08,
                difficulty_distribution={"easy": 0.3, "medium": 0.5, "hard": 0.2}
            ),
            "Computer Networks": TopicWeight(
                topic="Computer Networks",
                weight=0.08,
                difficulty_distribution={"easy": 0.3, "medium": 0.5, "hard": 0.2}
            )
        }
    
    def generate_mock_test(self, subject: str, difficulty_level: str, 
                          num_questions: int, duration_minutes: int) -> Dict:
        """Generate a mock test based on parameters"""
        
        if subject not in self.question_bank:
            raise ValueError(f"Subject {subject} not found in question bank")
        
        # Determine topic distribution based on weights
        selected_topics = []
        questions_per_topic = {}
        
        if difficulty_level == "mixed":
            # Use topic weights for distribution
            total_weight = sum(topic.weight for topic in self.topic_weights.values())
            for topic_name, topic_weight in self.topic_weights.items():
                if topic_name in self.question_bank[subject]:
                    topic_questions = int(num_questions * (topic_weight.weight / total_weight))
                    questions_per_topic[topic_name] = topic_questions
        else:
            # Equal distribution for specific difficulty
            available_topics = list(self.question_bank[subject].keys())
            questions_per_topic = {topic: num_questions // len(available_topics) 
                                 for topic in available_topics}
        
        # Generate questions
        test_questions = []
        question_id = 1
        
        for topic, count in questions_per_topic.items():
            if topic not in self.question_bank[subject]:
                continue
                
            available_questions = self.question_bank[subject][topic]
            
            for _ in range(count):
                # Filter by difficulty if specified
                if difficulty_level != "mixed":
                    filtered_questions = [q for q in available_questions 
                                        if q["difficulty"] == difficulty_level]
                else:
                    filtered_questions = available_questions
                
                if filtered_questions:
                    question = random.choice(filtered_questions)
                    test_questions.append({
                        "id": question_id,
                        "question": question["question"],
                        "topic": topic,
                        "difficulty": question["difficulty"],
                        "marks": question["marks"]
                    })
                    question_id += 1
        
        # Calculate total marks
        total_marks = sum(q["marks"] for q in test_questions)
        
        return {
            "questions": test_questions,
            "total_questions": len(test_questions),
            "total_marks": total_marks,
            "duration_minutes": duration_minutes,
            "subject": subject,
            "difficulty_level": difficulty_level
        }

class MockTestScheduler:
    """Schedule and manage mock tests based on study plan"""
    
    def __init__(self, data_storage_path: str = "tracking_data"):
        self.data_storage_path = data_storage_path
        self.schedules_file = os.path.join(data_storage_path, "mock_test_schedules.json")
        self.study_plans_file = os.path.join(data_storage_path, "study_plans.json")
        self.test_generator = MockTestGenerator()
        
        os.makedirs(data_storage_path, exist_ok=True)
        self.initialize_files()
    
    def initialize_files(self):
        """Initialize data files"""
        files = [self.schedules_file, self.study_plans_file]
        for file_path in files:
            if not os.path.exists(file_path):
                with open(file_path, 'w') as f:
                    json.dump([], f)
    
    def create_study_plan(self, start_date: datetime, end_date: datetime, 
                         target_score: float, weekly_test_frequency: int,
                         subjects: List[str], current_level: str) -> str:
        """Create a new study plan"""
        
        plan_id = f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        study_plan = StudyPlan(
            plan_id=plan_id,
            start_date=start_date,
            end_date=end_date,
            target_score=target_score,
            weekly_test_frequency=weekly_test_frequency,
            subjects=subjects,
            current_level=current_level,
            total_tests_scheduled=0,
            tests_completed=0
        )
        
        # Save study plan
        plans = self.load_study_plans()
        plans.append(asdict(study_plan))
        self.save_study_plans(plans)
        
        # Generate initial mock test schedule
        self.generate_mock_test_schedule(plan_id, study_plan)
        
        return plan_id
    
    def generate_mock_test_schedule(self, plan_id: str, study_plan: StudyPlan):
        """Generate mock test schedule based on study plan"""
        
        current_date = study_plan.start_date
        test_count = 0
        
        # Calculate days between tests
        total_days = (study_plan.end_date - study_plan.start_date).days
        days_between_tests = max(1, 7 // study_plan.weekly_test_frequency)
        
        while current_date <= study_plan.end_date:
            
            # Alternate between subjects
            subject_index = test_count % len(study_plan.subjects)
            subject = study_plan.subjects[subject_index]
            
            # Determine difficulty based on progress and level
            difficulty = self.determine_test_difficulty(study_plan, test_count)
            
            # Generate test details
            test_schedule = MockTestSchedule(
                test_id=f"test_{plan_id}_{test_count:03d}",
                scheduled_date=current_date,
                subject=subject,
                topics=self.select_topics_for_test(subject, study_plan.current_level),
                duration_minutes=180,  # 3 hours
                total_questions=65,    # Standard GATE format
                difficulty_level=difficulty,
                status="scheduled"
            )
            
            self.add_mock_test_schedule(test_schedule)
            
            current_date += timedelta(days=days_between_tests)
            test_count += 1
        
        # Update study plan with total tests
        plans = self.load_study_plans()
        for plan in plans:
            if plan["plan_id"] == plan_id:
                plan["total_tests_scheduled"] = test_count
                break
        self.save_study_plans(plans)
    
    def determine_test_difficulty(self, study_plan: StudyPlan, test_number: int) -> str:
        """Determine difficulty level for a test based on progress"""
        
        # Progressive difficulty
        if study_plan.current_level == "beginner":
            if test_number < 4:
                return "easy"
            elif test_number < 8:
                return "mixed"
            else:
                return "medium"
        
        elif study_plan.current_level == "intermediate":
            if test_number < 2:
                return "easy"
            elif test_number < 6:
                return "mixed"
            elif test_number < 10:
                return "medium"
            else:
                return "hard"
        
        else:  # advanced
            if test_number < 2:
                return "mixed"
            elif test_number < 4:
                return "medium"
            else:
                return "hard"
    
    def select_topics_for_test(self, subject: str, level: str) -> List[str]:
        """Select topics for a test based on subject and level"""
        
        topic_mapping = {
            "Technical": [
                "Engineering Mathematics",
                "Digital Logic",
                "Computer Organization",
                "Algorithms",
                "Data Structures",
                "Theory of Computation",
                "Compiler Design",
                "Operating System",
                "Databases",
                "Computer Networks"
            ],
            "Aptitude": [
                "Quantitative",
                "Verbal",
                "Analytical"
            ]
        }
        
        topics = topic_mapping.get(subject, [])
        
        if level == "beginner":
            return topics[:4]  # First 4 topics
        elif level == "intermediate":
            return topics[:7]  # First 7 topics
        else:
            return topics  # All topics
    
    def get_upcoming_tests(self, days_ahead: int = 7) -> List[MockTestSchedule]:
        """Get upcoming mock tests"""
        
        schedules = self.load_schedules()
        upcoming = []
        
        current_date = datetime.now()
        end_date = current_date + timedelta(days=days_ahead)
        
        for schedule_data in schedules:
            scheduled_date = datetime.fromisoformat(schedule_data["scheduled_date"])
            
            if (current_date <= scheduled_date <= end_date and 
                schedule_data["status"] == "scheduled"):
                
                schedule = MockTestSchedule(
                    test_id=schedule_data["test_id"],
                    scheduled_date=scheduled_date,
                    subject=schedule_data["subject"],
                    topics=schedule_data["topics"],
                    duration_minutes=schedule_data["duration_minutes"],
                    total_questions=schedule_data["total_questions"],
                    difficulty_level=schedule_data["difficulty_level"],
                    status=schedule_data["status"]
                )
                upcoming.append(schedule)
        
        return sorted(upcoming, key=lambda x: x.scheduled_date)
    
    def complete_mock_test(self, test_id: str, score: float, accuracy_percentage: float,
                          time_taken_minutes: int, notes: str = "") -> bool:
        """Mark a mock test as completed"""
        
        schedules = self.load_schedules()
        
        for schedule_data in schedules:
            if schedule_data["test_id"] == test_id:
                schedule_data["status"] = "completed"
                schedule_data["completed_date"] = datetime.now().isoformat()
                schedule_data["score"] = score
                schedule_data["accuracy_percentage"] = accuracy_percentage
                schedule_data["time_taken_minutes"] = time_taken_minutes
                schedule_data["notes"] = notes
                
                self.save_schedules(schedules)
                
                # Update study plan progress
                self.update_study_plan_progress(test_id)
                
                return True
        
        return False
    
    def update_study_plan_progress(self, test_id: str):
        """Update study plan progress after test completion"""
        
        # Extract plan ID from test ID
        plan_id = test_id.split('_')[1] + '_' + test_id.split('_')[2]
        
        plans = self.load_study_plans()
        
        for plan in plans:
            if plan["plan_id"] == plan_id:
                plan["tests_completed"] += 1
                
                # Adjust difficulty level based on performance
                if plan["tests_completed"] >= 3:
                    recent_tests = self.get_recent_tests(plan_id, 3)
                    avg_score = sum(test["score"] for test in recent_tests) / len(recent_tests)
                    
                    if avg_score >= 80 and plan["current_level"] == "intermediate":
                        plan["current_level"] = "advanced"
                    elif avg_score >= 60 and plan["current_level"] == "beginner":
                        plan["current_level"] = "intermediate"
                
                break
        
        self.save_study_plans(plans)
    
    def get_recent_tests(self, plan_id: str, count: int) -> List[Dict]:
        """Get recent completed tests for a study plan"""
        
        schedules = self.load_schedules()
        recent = []
        
        for schedule_data in schedules:
            if (schedule_data["test_id"].startswith(f"test_{plan_id}") and 
                schedule_data["status"] == "completed"):
                recent.append(schedule_data)
        
        # Sort by completion date and take the most recent
        recent.sort(key=lambda x: x.get("completed_date", ""), reverse=True)
        return recent[:count]
    
    def generate_progress_report(self, plan_id: str) -> Dict:
        """Generate progress report for a study plan"""
        
        plans = self.load_study_plans()
        plan = None
        
        for p in plans:
            if p["plan_id"] == plan_id:
                plan = p
                break
        
        if not plan:
            return {"error": "Study plan not found"}
        
        schedules = self.load_schedules()
        plan_tests = [s for s in schedules if s["test_id"].startswith(f"test_{plan_id}")]
        
        completed_tests = [s for s in plan_tests if s["status"] == "completed"]
        
        if completed_tests:
            avg_score = sum(s["score"] for s in completed_tests) / len(completed_tests)
            avg_accuracy = sum(s["accuracy_percentage"] for s in completed_tests) / len(completed_tests)
            avg_time = sum(s["time_taken_minutes"] for s in completed_tests) / len(completed_tests)
        else:
            avg_score = avg_accuracy = avg_time = 0
        
        # Score trend analysis
        scores = [s["score"] for s in completed_tests]
        trend = "stable"
        if len(scores) >= 3:
            recent_avg = sum(scores[-3:]) / 3
            earlier_avg = sum(scores[:-3]) / max(1, len(scores) - 3)
            if recent_avg > earlier_avg + 5:
                trend = "improving"
            elif recent_avg < earlier_avg - 5:
                trend = "declining"
        
        return {
            "plan_id": plan_id,
            "target_score": plan["target_score"],
            "current_level": plan["current_level"],
            "tests_completed": plan["tests_completed"],
            "total_tests_scheduled": plan["total_tests_scheduled"],
            "completion_rate": (plan["tests_completed"] / plan["total_tests_scheduled"] * 100) 
                             if plan["total_tests_scheduled"] > 0 else 0,
            "average_score": avg_score,
            "average_accuracy": avg_accuracy,
            "average_time_minutes": avg_time,
            "score_trend": trend,
            "weak_subjects": self.identify_weak_subjects(completed_tests),
            "recommendations": self.generate_recommendations(plan, completed_tests)
        }
    
    def identify_weak_subjects(self, completed_tests: List[Dict]) -> List[str]:
        """Identify subjects where performance is below average"""
        
        subject_scores = {}
        subject_counts = {}
        
        for test in completed_tests:
            subject = test["subject"]
            if subject not in subject_scores:
                subject_scores[subject] = 0
                subject_counts[subject] = 0
            
            subject_scores[subject] += test["score"]
            subject_counts[subject] += 1
        
        # Calculate average scores per subject
        subject_averages = {}
        for subject in subject_scores:
            subject_averages[subject] = subject_scores[subject] / subject_counts[subject]
        
        # Find subjects below overall average
        if not subject_averages:
            return []
        
        overall_avg = sum(subject_averages.values()) / len(subject_averages)
        weak_subjects = [subject for subject, avg in subject_averages.items() 
                          if avg < overall_avg - 5]
        
        return weak_subjects
    
    def generate_recommendations(self, plan: Dict, completed_tests: List[Dict]) -> List[str]:
        """Generate personalized recommendations"""
        
        recommendations = []
        
        # Completion rate recommendation
        completion_rate = (plan["tests_completed"] / max(1, plan["total_tests_scheduled"])) * 100
        if completion_rate < 80:
            recommendations.append("Increase mock test completion rate to improve consistency")
        
        # Score improvement recommendation
        if completed_tests:
            avg_score = sum(t["score"] for t in completed_tests) / len(completed_tests)
            if avg_score < plan["target_score"] - 10:
                recommendations.append("Focus on strengthening fundamentals before moving to advanced topics")
            elif avg_score < plan["target_score"] - 5:
                recommendations.append("Practice more medium-difficulty questions to bridge the gap")
        
        # Time management recommendation
        if completed_tests:
            avg_time = sum(t["time_taken_minutes"] for t in completed_tests) / len(completed_tests)
            if avg_time > 200:  # More than 3 hours 20 minutes
                recommendations.append("Work on time management - practice with timed sections")
        
        # Subject-specific recommendations
        weak_subjects = self.identify_weak_subjects(completed_tests)
        if weak_subjects:
            recommendations.append(f"Focus extra attention on weak areas: {', '.join(weak_subjects)}")
        
        # Level advancement recommendation
        if plan["current_level"] == "beginner" and completed_tests:
            avg_score = sum(t["score"] for t in completed_tests[-3:]) / min(3, len(completed_tests))
            if avg_score >= 70:
                recommendations.append("Ready to advance to intermediate level")
        
        if not recommendations:
            recommendations.append("Great progress! Keep up the consistent practice")
        
        return recommendations
    
    def load_schedules(self) -> List[Dict]:
        """Load mock test schedules"""
        try:
            with open(self.schedules_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_schedules(self, schedules: List[Dict]):
        """Save mock test schedules"""
        with open(self.schedules_file, 'w') as f:
            json.dump(schedules, f, indent=2, default=str)
    
    def load_study_plans(self) -> List[Dict]:
        """Load study plans"""
        try:
            with open(self.study_plans_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_study_plans(self, plans: List[Dict]):
        """Save study plans"""
        with open(self.study_plans_file, 'w') as f:
            json.dump(plans, f, indent=2, default=str)
    
    def add_mock_test_schedule(self, schedule: MockTestSchedule):
        """Add a mock test schedule"""
        schedules = self.load_schedules()
        schedule_dict = asdict(schedule)
        schedule_dict["scheduled_date"] = schedule.scheduled_date.isoformat()
        if schedule.completed_date:
            schedule_dict["completed_date"] = schedule.completed_date.isoformat()
        schedules.append(schedule_dict)
        self.save_schedules(schedules)

# ===== VOICE COMMAND INTEGRATION =====

class MockTestVoiceCommands:
    """Voice command processing for mock tests"""
    
    def __init__(self, scheduler: MockTestScheduler):
        self.scheduler = scheduler
    
    def process_command(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process voice command and return (response_type, data)"""
        
        command = command.lower().strip()
        
        # Schedule mock test
        if "schedule" in command and "mock" in command:
            return self.process_schedule_command(command)
        
        # Show upcoming tests
        elif ("upcoming" in command or "next" in command) and "test" in command:
            return self.process_upcoming_command(command)
        
        # Complete test
        elif "complete" in command and "test" in command:
            return self.process_complete_command(command)
        
        # Progress report
        elif "progress" in command and "report" in command:
            return self.process_progress_command(command)
        
        return "unknown", None
    
    def process_schedule_command(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process schedule mock test command"""
        
        # Extract subject
        subjects = ["technical", "aptitude"]
        subject = "Technical"  # Default
        
        for subj in subjects:
            if subj in command:
                subject = subj.capitalize()
                break
        
        # Extract date (simplified - would need better NLP in production)
        import re
        date_match = re.search(r'(\d+)\s*day', command)
        days_ahead = int(date_match.group(1)) if date_match else 3
        
        scheduled_date = datetime.now() + timedelta(days=days_ahead)
        
        # Create schedule
        test_schedule = MockTestSchedule(
            test_id=f"voice_scheduled_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            scheduled_date=scheduled_date,
            subject=subject,
            topics=[f"General {subject}"],
            duration_minutes=180,
            total_questions=65,
            difficulty_level="mixed",
            status="scheduled"
        )
        
        self.scheduler.add_mock_test_schedule(test_schedule)
        
        return "schedule_created", {
            "test_id": test_schedule.test_id,
            "subject": subject,
            "scheduled_date": scheduled_date,
            "message": f"Mock test scheduled for {subject} on {scheduled_date.strftime('%Y-%m-%d')}"
        }
    
    def process_upcoming_command(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process upcoming tests command"""
        
        upcoming = self.scheduler.get_upcoming_tests(days_ahead=7)
        
        if upcoming:
            message = f"You have {len(upcoming)} upcoming mock tests: "
            for test in upcoming[:3]:  # Show first 3
                message += f"{test.subject} on {test.scheduled_date.strftime('%Y-%m-%d')}, "
            message = message.rstrip(", ")
        else:
            message = "No upcoming mock tests scheduled"
        
        return "upcoming_tests", {
            "count": len(upcoming),
            "tests": upcoming,
            "message": message
        }
    
    def process_complete_command(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process complete test command"""
        
        # Extract score
        import re
        score_match = re.search(r'(\d+)%', command)
        accuracy = float(score_match.group(1)) if score_match else 75.0
        
        # Get most recent scheduled test
        upcoming = self.scheduler.get_upcoming_tests(days_ahead=1)
        
        if upcoming:
            test = upcoming[0]
            success = self.scheduler.complete_mock_test(
                test.test_id, accuracy, accuracy, 180, "Completed via voice command"
            )
            
            if success:
                return "test_completed", {
                    "test_id": test.test_id,
                    "score": accuracy,
                    "message": f"Mock test completed with {accuracy}% accuracy"
                }
        
        return "error", {
            "message": "No scheduled test found to complete"
        }
    
    def process_progress_command(self, command: str) -> Tuple[str, Optional[Dict]]:
        """Process progress report command"""
        
        # Get most recent study plan
        plans = self.scheduler.load_study_plans()
        
        if plans:
            latest_plan = plans[-1]
            report = self.scheduler.generate_progress_report(latest_plan["plan_id"])
            
            message = f"Study plan progress: {report['tests_completed']}/{report['total_tests_scheduled']} tests completed. "
            message += f"Average score: {report['average_score']:.1f}%. "
            message += f"Trend: {report['score_trend']}"
            
            return "progress_report", {
                "report": report,
                "message": message
            }
        
        return "error", {
            "message": "No study plan found"
        }

if __name__ == "__main__":
    # Test the mock test scheduler
    scheduler = MockTestScheduler()
    voice_commands = MockTestVoiceCommands(scheduler)
    
    print("GATE Mock Test Scheduler initialized!")
    print("Available voice commands:")
    print("- 'Schedule mock test Technical in 3 days'")
    print("- 'Show upcoming tests'")
    print("- 'Complete test with 85%'")
    print("- 'Show progress report'")
    
    # Create a sample study plan
    start_date = datetime.now()
    end_date = start_date + timedelta(days=30)
    
    plan_id = scheduler.create_study_plan(
        start_date=start_date,
        end_date=end_date,
        target_score=85.0,
        weekly_test_frequency=2,
        subjects=["Technical", "Aptitude"],
        current_level="intermediate"
    )
    
    print(f"\nCreated study plan: {plan_id}")
    print(f"Plan duration: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # Show upcoming tests
    upcoming = scheduler.get_upcoming_tests(7)
    print(f"\nUpcoming tests (next 7 days): {len(upcoming)}")
    for test in upcoming[:3]:
        print(f"- {test.subject} on {test.scheduled_date.strftime('%Y-%m-%d')} ({test.difficulty_level})")
    
    # Generate progress report
    report = scheduler.generate_progress_report(plan_id)
    print(f"\nProgress Report:")
    print(f"- Tests completed: {report['tests_completed']}/{report['total_tests_scheduled']}")
    print(f"- Average score: {report['average_score']:.1f}%")
    print(f"- Score trend: {report['score_trend']}")
    print(f"- Recommendations: {len(report['recommendations'])}")