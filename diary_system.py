# ===== SOLAR AI DIARY SYSTEM =====
# Transforms all academic events into diary format with AI-driven point assignment

import json
import os
import datetime
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DiaryEntryType(Enum):
    STUDY_SESSION = "study_session"
    ASSIGNMENT = "assignment"
    EXAM = "exam"
    MOCK_TEST = "mock_test"
    ACHIEVEMENT = "achievement"
    MILESTONE = "milestone"
    REFLECTION = "reflection"

class EmotionalTone(Enum):
    ACCOMPLISHED = "accomplished"
    CHALLENGED = "challenged"
    MOTIVATED = "motivated"
    FRUSTRATED = "frustrated"
    PROUD = "proud"
    REFLECTIVE = "reflective"
    EXCITED = "excited"
    DETERMINED = "determined"

@dataclass
class DiaryEntry:
    entry_id: str
    date: datetime
    entry_type: DiaryEntryType
    title: str
    content: str
    emotional_tone: EmotionalTone
    tags: List[str]
    xp_suggested: int  # AI-suggested XP
    xp_reasoning: str  # AI reasoning for XP assignment
    reflection_prompts: List[str]
    related_entries: List[str]  # IDs of related entries
    weather: str  # Simulated weather for mood context
    mood: str  # User's mood during the activity
    location: str  # Where the activity took place
    photos: List[str]  # File paths to related images/documents

class AIPointAssignmentEngine:
    """AI engine for intelligent point assignment based on various factors"""
    
    def __init__(self):
        self.difficulty_multipliers = {
            "beginner": 1.0,
            "intermediate": 1.5,
            "advanced": 2.0,
            "expert": 3.0
        }
        
        self.emotion_multipliers = {
            EmotionalTone.ACCOMPLISHED: 1.2,
            EmotionalTone.CHALLENGED: 1.3,
            EmotionalTone.MOTIVATED: 1.1,
            EmotionalTone.FRUSTRATED: 1.4,  # Overcoming frustration is valuable
            EmotionalTone.PROUD: 1.3,
            EmotionalTone.REFLECTIVE: 1.0,
            EmotionalTone.EXCITED: 1.2,
            EmotionalTone.DETERMINED: 1.3
        }
        
        self.base_xp_rates = {
            DiaryEntryType.STUDY_SESSION: 50,
            DiaryEntryType.ASSIGNMENT: 100,
            DiaryEntryType.EXAM: 150,
            DiaryEntryType.MOCK_TEST: 120,
            DiaryEntryType.ACHIEVEMENT: 200,
            DiaryEntryType.MILESTONE: 300,
            DiaryEntryType.REFLECTION: 25
        }
    
    def calculate_xp(self, entry: DiaryEntry, context: Dict) -> Tuple[int, str]:
        """
        Calculate XP based on AI analysis of the entry
        Returns: (xp_amount, reasoning)
        """
        
        # Base XP from entry type
        base_xp = self.base_xp_rates.get(entry.entry_type, 50)
        
        # Apply emotional multiplier
        emotion_multiplier = self.emotion_multipliers.get(entry.emotional_tone, 1.0)
        
        # Analyze content for complexity indicators
        complexity_score = self._analyze_complexity(entry.content)
        
        # Check for learning breakthroughs
        breakthrough_bonus = self._detect_breakthroughs(entry.content)
        
        # Time-based bonuses (studying during challenging times)
        time_bonus = self._calculate_time_bonus(entry.date)
        
        # Consistency bonus (related entries show dedication)
        consistency_bonus = len(entry.related_entries) * 10
        
        # Calculate final XP
        final_xp = int(
            base_xp * emotion_multiplier * complexity_score + 
            breakthrough_bonus + time_bonus + consistency_bonus
        )
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            entry, base_xp, emotion_multiplier, complexity_score,
            breakthrough_bonus, time_bonus, consistency_bonus, final_xp
        )
        
        return final_xp, reasoning
    
    def _analyze_complexity(self, content: str) -> float:
        """Analyze content complexity to adjust XP"""
        complexity_indicators = [
            "quantum", "advanced", "complex", "algorithm", "theorem",
            "derivation", "proof", "optimization", "neural", "machine learning"
        ]
        
        content_lower = content.lower()
        complexity_count = sum(1 for indicator in complexity_indicators if indicator in content_lower)
        
        # Return multiplier between 1.0 and 2.0 based on complexity
        return min(2.0, 1.0 + (complexity_count * 0.1))
    
    def _detect_breakthroughs(self, content: str) -> int:
        """Detect learning breakthroughs for bonus XP"""
        breakthrough_phrases = [
            "finally understood", "breakthrough", "aha moment", "it clicked",
            "suddenly makes sense", "epiphany", "lightbulb moment"
        ]
        
        content_lower = content.lower()
        breakthroughs = sum(1 for phrase in breakthrough_phrases if phrase in content_lower)
        
        return breakthroughs * 50  # 50 XP per breakthrough
    
    def _calculate_time_bonus(self, entry_date: datetime) -> int:
        """Bonus for studying during challenging times (early morning, late night)"""
        hour = entry_date.hour
        
        if 5 <= hour <= 7:  # Early morning
            return 30
        elif 22 <= hour <= 24:  # Late night
            return 40
        elif 0 <= hour <= 4:  # After midnight
            return 60
        else:
            return 0
    
    def _generate_reasoning(self, entry: DiaryEntry, base_xp: int, emotion_multiplier: float,
                            complexity_score: float, breakthrough_bonus: int, time_bonus: int,
                            consistency_bonus: int, final_xp: int) -> str:
        """Generate AI reasoning for XP assignment"""
        
        reasoning_parts = []
        
        reasoning_parts.append(f"Base XP for {entry.entry_type.value.replace('_', ' ').title()}: {base_xp}")
        
        if emotion_multiplier > 1.0:
            reasoning_parts.append(f"Emotional intensity bonus: ×{emotion_multiplier:.1f}")
        
        if complexity_score > 1.0:
            reasoning_parts.append(f"Complexity bonus: +{(complexity_score - 1.0) * 100:.0f}%")
        
        if breakthrough_bonus > 0:
            reasoning_parts.append(f"Learning breakthrough bonus: +{breakthrough_bonus} XP")
        
        if time_bonus > 0:
            reasoning_parts.append(f"Dedication time bonus: +{time_bonus} XP")
        
        if consistency_bonus > 0:
            reasoning_parts.append(f"Consistency bonus: +{consistency_bonus} XP")
        
        reasoning_parts.append(f"Total: {final_xp} XP")
        
        return " | ".join(reasoning_parts)

class DiaryTransformer:
    """Transforms academic events into diary entries"""
    
    def __init__(self):
        self.ai_engine = AIPointAssignmentEngine()
        self.entries = []
        self.diary_file = "tracking_data/diary_entries.json"
        self._load_existing_entries()
    
    def _load_existing_entries(self):
        """Load existing diary entries"""
        try:
            if os.path.exists(self.diary_file):
                with open(self.diary_file, 'r') as f:
                    data = json.load(f)
                    self.entries = [self._dict_to_entry(item) for item in data]
        except Exception as e:
            logger.error(f"Error loading diary entries: {e}")
            self.entries = []
    
    def _dict_to_entry(self, data: Dict) -> DiaryEntry:
        """Convert dictionary to DiaryEntry object"""
        return DiaryEntry(
            entry_id=data['entry_id'],
            date=datetime.fromisoformat(data['date']),
            entry_type=DiaryEntryType(data['entry_type']),
            title=data['title'],
            content=data['content'],
            emotional_tone=EmotionalTone(data['emotional_tone']),
            tags=data['tags'],
            xp_suggested=data['xp_suggested'],
            xp_reasoning=data['xp_reasoning'],
            reflection_prompts=data['reflection_prompts'],
            related_entries=data['related_entries'],
            weather=data['weather'],
            mood=data['mood'],
            location=data['location'],
            photos=data['photos']
        )
    
    def transform_study_session(self, session: Dict) -> DiaryEntry:
        """Transform a study session into a diary entry"""
        
        # Generate emotional tone based on session characteristics
        emotional_tone = self._determine_study_emotion(session)
        
        # Create narrative content
        content = self._create_study_session_narrative(session)
        
        # Generate reflection prompts
        reflection_prompts = self._generate_study_reflections(session)
        
        # Find related entries
        related_entries = self._find_related_entries(session.get('program', ''), session.get('topic', ''))
        
        entry = DiaryEntry(
            entry_id=f"diary_study_{session.get('session_id', 'unknown')}",
            date=datetime.fromisoformat(session.get('start_time', datetime.now().isoformat())),
            entry_type=DiaryEntryType.STUDY_SESSION,
            title=f"Study Session: {session.get('topic', 'General Study')}",
            content=content,
            emotional_tone=emotional_tone,
            tags=[session.get('program', ''), session.get('topic', ''), 'study', 'learning'],
            xp_suggested=0,  # Will be calculated by AI
            xp_reasoning="",  # Will be generated by AI
            reflection_prompts=reflection_prompts,
            related_entries=related_entries,
            weather=self._generate_weather(),
            mood=self._determine_mood_from_emotion(emotional_tone),
            location=self._generate_location(),
            photos=[]
        )
        
        # Calculate AI-suggested XP
        context = {"session_data": session}
        xp_suggested, xp_reasoning = self.ai_engine.calculate_xp(entry, context)
        entry.xp_suggested = xp_suggested
        entry.xp_reasoning = xp_reasoning
        
        return entry
    
    def _determine_study_emotion(self, session: Dict) -> EmotionalTone:
        """Determine emotional tone from session data"""
        duration = session.get('duration_minutes', 0)
        notes = session.get('notes', '').lower()
        
        if duration >= 120:  # 2+ hours
            return EmotionalTone.DETERMINED
        elif any(word in notes for word in ['difficult', 'challenging', 'struggle']):
            return EmotionalTone.CHALLENGED
        elif any(word in notes for word in ['breakthrough', 'finally', 'understood']):
            return EmotionalTone.PROUD
        elif duration >= 60:
            return EmotionalTone.ACCOMPLISHED
        else:
            return EmotionalTone.MOTIVATED
    
    def _create_study_session_narrative(self, session: Dict) -> str:
        """Create a narrative description of the study session"""
        program = session.get('program', 'Unknown Program')
        topic = session.get('topic', 'General Topic')
        duration = session.get('duration_minutes', 0)
        notes = session.get('notes', '')
        
        narrative = f"Today I dedicated {duration} minutes to studying {topic} as part of my {program} program. "
        
        if duration >= 60:
            narrative += f"This was a substantial study session that allowed me to dive deep into the material. "
        elif duration >= 30:
            narrative += f"I made good progress during this focused study period. "
        else:
            narrative += f"Even in this shorter session, I stayed focused and productive. "
        
        if notes:
            narrative += f"My thoughts: {notes}"
        else:
            narrative += "I feel good about the progress I made today."
        
        return narrative
    
    def _generate_study_reflections(self, session: Dict) -> List[str]:
        """Generate reflection prompts for study sessions"""
        return [
            "What was the most challenging concept you encountered today?",
            "How can you apply what you learned in practical situations?",
            "What connections did you make between this topic and previous knowledge?",
            "What would you like to explore further about this subject?"
        ]
    
    def _find_related_entries(self, program: str, topic: str) -> List[str]:
        """Find related diary entries by program and topic"""
        related = []
        for entry in self.entries:
            if program in entry.tags or topic in entry.tags:
                related.append(entry.entry_id)
        return related[:3]  # Limit to 3 most recent related entries
    
    def _generate_weather(self) -> str:
        """Generate simulated weather for mood context"""
        weather_options = [
            "Sunny and bright", "Cloudy but pleasant", "Rainy and contemplative",
            "Stormy and intense", "Clear and crisp", "Foggy and mysterious"
        ]
        import random
        return random.choice(weather_options)
    
    def _determine_mood_from_emotion(self, emotion: EmotionalTone) -> str:
        """Convert emotional tone to mood description"""
        mood_map = {
            EmotionalTone.ACCOMPLISHED: "Focused and satisfied",
            EmotionalTone.CHALLENGED: "Determined to overcome obstacles",
            EmotionalTone.MOTIVATED: "Energetic and optimistic",
            EmotionalTone.FRUSTRATED: "Struggling but persistent",
            EmotionalTone.PROUD: "Confident and accomplished",
            EmotionalTone.REFLECTIVE: "Thoughtful and introspective",
            EmotionalTone.EXCITED: "Enthusiastic and eager",
            EmotionalTone.DETERMINED: "Resolute and committed"
        }
        return mood_map.get(emotion, "Balanced and steady")
    
    def _generate_location(self) -> str:
        """Generate study location"""
        locations = [
            "My study desk", "The library", "Home office", "Quiet corner",
            "Study room", "Coffee shop", "University campus", "My room"
        ]
        import random
        return random.choice(locations)
    
    def save_entry(self, entry: DiaryEntry):
        """Save diary entry to file"""
        try:
            self.entries.append(entry)
            
            # Convert to dictionary for JSON serialization
            entry_dict = {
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
                'related_entries': entry.related_entries,
                'weather': entry.weather,
                'mood': entry.mood,
                'location': entry.location,
                'photos': entry.photos
            }
            
            # Load existing data
            existing_data = []
            if os.path.exists(self.diary_file):
                with open(self.diary_file, 'r') as f:
                    existing_data = json.load(f)
            
            # Add new entry
            existing_data.append(entry_dict)
            
            # Save back to file
            with open(self.diary_file, 'w') as f:
                json.dump(existing_data, f, indent=2, default=str)
                
            logger.info(f"Diary entry saved: {entry.title}")
            
        except Exception as e:
            logger.error(f"Error saving diary entry: {e}")
    
    def get_diary_entries(self, start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None,
                         entry_type: Optional[DiaryEntryType] = None) -> List[DiaryEntry]:
        """Get diary entries with optional filtering"""
        
        filtered_entries = []
        
        for entry in self.entries:
            # Apply filters
            if start_date and entry.date < start_date:
                continue
            if end_date and entry.date > end_date:
                continue
            if entry_type and entry.entry_type != entry_type:
                continue
                
            filtered_entries.append(entry)
        
        # Sort by date (newest first)
        filtered_entries.sort(key=lambda x: x.date, reverse=True)
        
        return filtered_entries
    
    def generate_diary_summary(self, date: datetime) -> Dict:
        """Generate a daily diary summary"""
        
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        
        day_entries = self.get_diary_entries(start_date=start_of_day, end_date=end_of_day)
        
        if not day_entries:
            return {
                "date": date.strftime("%Y-%m-%d"),
                "total_entries": 0,
                "total_xp_suggested": 0,
                "dominant_emotion": None,
                "summary": "No academic activities recorded today.",
                "key_achievements": [],
                "reflection": "Consider what you'd like to accomplish tomorrow."
            }
        
        # Calculate statistics
        total_xp = sum(entry.xp_suggested for entry in day_entries)
        emotions = [entry.emotional_tone for entry in day_entries]
        dominant_emotion = max(set(emotions), key=emotions.count)
        
        # Generate summary
        summary = self._generate_daily_summary(day_entries)
        
        # Extract key achievements
        achievements = self._extract_achievements(day_entries)
        
        # Generate reflection
        reflection = self._generate_daily_reflection(day_entries)
        
        return {
            "date": date.strftime("%Y-%m-%d"),
            "total_entries": len(day_entries),
            "total_xp_suggested": total_xp,
            "dominant_emotion": dominant_emotion.value,
            "summary": summary,
            "key_achievements": achievements,
            "reflection": reflection,
            "study_hours": sum(
                1 for entry in day_entries 
                if entry.entry_type == DiaryEntryType.STUDY_SESSION
            ),
            "assignments_completed": sum(
                1 for entry in day_entries 
                if entry.entry_type == DiaryEntryType.ASSIGNMENT
            )
        }
    
    def _generate_daily_summary(self, entries: List[DiaryEntry]) -> str:
        """Generate a narrative summary of the day"""
        
        if len(entries) == 1:
            return f"Today was focused on {entries[0].title.lower()}. {entries[0].mood}"
        
        activities = [entry.entry_type.value.replace('_', ' ') for entry in entries]
        unique_activities = list(set(activities))
        
        if len(unique_activities) == 1:
            return f"Today was dedicated to {unique_activities[0]} with {len(entries)} different sessions."
        else:
            return f"Today was a varied day with {', '.join(unique_activities[:-1])} and {unique_activities[-1]}."
    
    def _extract_achievements(self, entries: List[DiaryEntry]) -> List[str]:
        """Extract key achievements from entries"""
        
        achievements = []
        
        for entry in entries:
            if entry.xp_suggested >= 150:  # High XP indicates significant achievement
                achievements.append(entry.title)
            elif "breakthrough" in entry.content.lower():
                achievements.append(f"Breakthrough in {entry.title}")
        
        return achievements[:3]  # Limit to top 3 achievements
    
    def _generate_daily_reflection(self, entries: List[DiaryEntry]) -> str:
        """Generate a reflection prompt for the day"""
        
        emotions = [entry.emotional_tone for entry in entries]
        
        if EmotionalTone.FRUSTRATED in emotions:
            return "You faced challenges today. What did they teach you about your learning process?"
        elif EmotionalTone.PROUD in emotions:
            return "You accomplished something significant today. How can you build on this success?"
        elif len(entries) >= 3:
            return "You had a productive day. Which activity felt most meaningful and why?"
        else:
            return "What would you like to explore more deeply tomorrow?"

# ===== INTEGRATION WITH EXISTING SYSTEMS =====

class EnhancedSOLARAIWithDiary:
    """Enhanced SOLAR AI with diary capabilities and AI point assignment"""
    
    def __init__(self):
        self.diary_transformer = DiaryTransformer()
        self.user_profile = None  # Will be set by main system
        
    def process_study_session_with_diary(self, session_data: Dict) -> Tuple[bool, str]:
        """Process study session and create diary entry"""
        
        try:
            # Transform to diary entry
            diary_entry = self.diary_transformer.transform_study_session(session_data)
            
            # Save the diary entry
            self.diary_transformer.save_entry(diary_entry)
            
            # Return success with diary summary
            summary = f"Study session logged! Diary entry created: '{diary_entry.title}' with {diary_entry.xp_suggested} XP suggested by AI."
            
            return True, summary
            
        except Exception as e:
            logger.error(f"Error processing study session with diary: {e}")
            return False, "Error creating diary entry"
    
    def get_diary_summary(self, date: datetime) -> Dict:
        """Get diary summary for a specific date"""
        return self.diary_transformer.generate_diary_summary(date)
    
    def get_diary_entries(self, **kwargs) -> List[DiaryEntry]:
        """Get diary entries with filtering"""
        return self.diary_transformer.get_diary_entries(**kwargs)

if __name__ == "__main__":
    # Test the diary system
    diary_system = DiaryTransformer()
    
    # Sample study session
    sample_session = {
        'session_id': 'test_session_001',
        'program': 'IIT_Madras_DS',
        'topic': 'Machine Learning Algorithms',
        'duration_minutes': 90,
        'start_time': datetime.now().isoformat(),
        'end_time': (datetime.now() + timedelta(minutes=90)).isoformat(),
        'notes': 'Finally understood gradient descent optimization. The breakthrough came when I visualized the loss function surface.'
    }
    
    # Transform to diary entry
    entry = diary_system.transform_study_session(sample_session)
    diary_system.save_entry(entry)
    
    print(f"Diary entry created: {entry.title}")
    print(f"AI-suggested XP: {entry.xp_suggested}")
    print(f"Reasoning: {entry.xp_reasoning}")
    print(f"Content: {entry.content}")