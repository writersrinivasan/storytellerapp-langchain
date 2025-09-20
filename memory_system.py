"""
Memory and personalization system for the LangChain Storyteller.
Handles user preferences, story continuity, and personalized experiences.
"""

from typing import Dict, List, Optional, Any
import json
import sqlite3
from datetime import datetime, timedelta
from langchain.memory import ConversationBufferWindowMemory, ConversationSummaryBufferMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
import numpy as np
from collections import defaultdict


class PersonalizationEngine:
    """Handles user personalization and preference learning."""
    
    def __init__(self, db_connection):
        self.conn = db_connection
        self._init_personalization_tables()
        
    def _init_personalization_tables(self):
        """Initialize database tables for personalization data."""
        cursor = self.conn.cursor()
        
        # User preferences and patterns
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id TEXT,
                preference_type TEXT,
                preference_value TEXT,
                confidence_score REAL,
                last_updated TIMESTAMP,
                PRIMARY KEY (user_id, preference_type, preference_value)
            )
        ''')
        
        # Story choice patterns
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS choice_patterns (
                user_id TEXT,
                choice_category TEXT,
                choice_frequency INTEGER,
                last_choice_date TIMESTAMP,
                PRIMARY KEY (user_id, choice_category)
            )
        ''')
        
        # Engagement metrics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS engagement_metrics (
                user_id TEXT,
                metric_name TEXT,
                metric_value REAL,
                recorded_at TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def update_user_preferences(self, user_id: str, story_choices: List[str], 
                              story_rating: Optional[int] = None):
        """Update user preferences based on story choices and feedback."""
        cursor = self.conn.cursor()
        
        # Analyze choice patterns
        choice_categories = self._categorize_choices(story_choices)
        
        for category, frequency in choice_categories.items():
            cursor.execute('''
                INSERT OR REPLACE INTO choice_patterns 
                (user_id, choice_category, choice_frequency, last_choice_date)
                VALUES (?, ?, COALESCE((SELECT choice_frequency FROM choice_patterns 
                                     WHERE user_id=? AND choice_category=?), 0) + ?, ?)
            ''', (user_id, category, user_id, category, frequency, datetime.now()))
        
        # Update engagement metrics
        if story_rating:
            cursor.execute('''
                INSERT INTO engagement_metrics (user_id, metric_name, metric_value, recorded_at)
                VALUES (?, 'story_rating', ?, ?)
            ''', (user_id, story_rating, datetime.now()))
        
        self.conn.commit()
    
    def _categorize_choices(self, choices: List[str]) -> Dict[str, int]:
        """Categorize user choices to identify patterns."""
        categories = defaultdict(int)
        
        emotional_keywords = ['relationship', 'family', 'love', 'feelings', 'emotional', 'heart']
        practical_keywords = ['work', 'career', 'money', 'practical', 'responsible', 'plan']
        adventurous_keywords = ['adventure', 'risk', 'bold', 'new', 'change', 'explore']
        
        for choice in choices:
            choice_lower = choice.lower()
            
            if any(keyword in choice_lower for keyword in emotional_keywords):
                categories['emotional'] += 1
            elif any(keyword in choice_lower for keyword in practical_keywords):
                categories['practical'] += 1
            elif any(keyword in choice_lower for keyword in adventurous_keywords):
                categories['adventurous'] += 1
            else:
                categories['balanced'] += 1
        
        return dict(categories)
    
    def get_personalized_recommendations(self, user_id: str) -> Dict[str, Any]:
        """Get personalized story recommendations based on user history."""
        cursor = self.conn.cursor()
        
        # Get choice patterns
        cursor.execute('''
            SELECT choice_category, choice_frequency 
            FROM choice_patterns 
            WHERE user_id = ?
            ORDER BY choice_frequency DESC
        ''', (user_id,))
        
        choice_patterns = cursor.fetchall()
        
        # Get average rating
        cursor.execute('''
            SELECT AVG(metric_value) 
            FROM engagement_metrics 
            WHERE user_id = ? AND metric_name = 'story_rating'
        ''', (user_id,))
        
        avg_rating = cursor.fetchone()[0] or 3.0
        
        # Generate recommendations
        recommendations = self._generate_recommendations(choice_patterns, avg_rating)
        
        return recommendations
    
    def _generate_recommendations(self, choice_patterns: List[tuple], 
                                avg_rating: float) -> Dict[str, Any]:
        """Generate story recommendations based on user patterns."""
        if not choice_patterns:
            return {
                "recommended_themes": ["Career Transition & Purpose", "Family Dynamics & Legacy"],
                "recommended_mood": "Contemplative & Thoughtful",
                "recommended_character": "Accomplished Professional",
                "confidence": 0.3
            }
        
        # Analyze dominant pattern
        dominant_pattern = choice_patterns[0][0] if choice_patterns else 'balanced'
        
        theme_mapping = {
            'emotional': ["Romantic Relationships & Love", "Family Dynamics & Legacy"],
            'practical': ["Career Transition & Purpose", "Entrepreneurship & Innovation"],
            'adventurous': ["Midlife Adventure & Discovery", "Personal Growth & Healing"],
            'balanced': ["Mystery & Suspense", "Historical Fiction"]
        }
        
        mood_mapping = {
            'emotional': "Romantic & Emotional",
            'practical': "Contemplative & Thoughtful", 
            'adventurous': "Adventurous & Exciting",
            'balanced': "Dramatic & Intense"
        }
        
        character_mapping = {
            'emotional': "Parent/Family Person",
            'practical': "Accomplished Professional",
            'adventurous': "Adventurous Traveler",
            'balanced': "Creative Artist/Writer"
        }
        
        return {
            "recommended_themes": theme_mapping.get(dominant_pattern, theme_mapping['balanced']),
            "recommended_mood": mood_mapping.get(dominant_pattern, mood_mapping['balanced']),
            "recommended_character": character_mapping.get(dominant_pattern, character_mapping['balanced']),
            "confidence": min(0.9, len(choice_patterns) * 0.2),
            "reasoning": f"Based on your preference for {dominant_pattern} choices"
        }


class EnhancedMemorySystem:
    """Enhanced memory system for story continuity and context."""
    
    def __init__(self, llm, max_memory_length: int = 2000):
        self.llm = llm
        self.max_memory_length = max_memory_length
        
        # Different memory types for different purposes
        self.conversation_memory = ConversationBufferWindowMemory(
            k=10,
            return_messages=True,
            memory_key="chat_history"
        )
        
        self.story_summary_memory = ConversationSummaryBufferMemory(
            llm=llm,
            max_token_limit=max_memory_length,
            return_messages=True,
            memory_key="story_summary"
        )
        
        # Character and world state tracking
        self.character_state = {}
        self.world_state = {}
        self.story_events = []
        
    def add_story_event(self, event_type: str, event_description: str, 
                       characters_involved: List[str], consequences: List[str]):
        """Add a significant story event to memory."""
        event = {
            "type": event_type,
            "description": event_description,
            "characters": characters_involved,
            "consequences": consequences,
            "timestamp": datetime.now().isoformat()
        }
        
        self.story_events.append(event)
        
        # Keep only recent events to manage memory
        if len(self.story_events) > 20:
            self.story_events = self.story_events[-15:]
    
    def update_character_state(self, character_name: str, updates: Dict[str, Any]):
        """Update character's emotional, physical, or situational state."""
        if character_name not in self.character_state:
            self.character_state[character_name] = {}
        
        self.character_state[character_name].update(updates)
        self.character_state[character_name]["last_updated"] = datetime.now().isoformat()
    
    def update_world_state(self, location: str, situation: str, time_context: str):
        """Update the world/environment state."""
        self.world_state.update({
            "current_location": location,
            "current_situation": situation,
            "time_context": time_context,
            "last_updated": datetime.now().isoformat()
        })
    
    def get_relevant_context(self, query: str = None) -> Dict[str, Any]:
        """Get relevant context for story continuation."""
        context = {
            "conversation_history": self.conversation_memory.load_memory_variables({})["chat_history"],
            "story_summary": self.story_summary_memory.load_memory_variables({})["story_summary"],
            "recent_events": self.story_events[-5:] if self.story_events else [],
            "character_states": self.character_state,
            "world_state": self.world_state
        }
        
        # If query provided, filter relevant information
        if query:
            context["relevant_events"] = self._filter_relevant_events(query)
        
        return context
    
    def _filter_relevant_events(self, query: str) -> List[Dict]:
        """Filter story events relevant to the current query."""
        query_lower = query.lower()
        relevant_events = []
        
        for event in self.story_events:
            if (query_lower in event["description"].lower() or 
                any(char.lower() in query_lower for char in event["characters"])):
                relevant_events.append(event)
        
        return relevant_events
    
    def generate_context_summary(self) -> str:
        """Generate a concise summary of current story context."""
        context = self.get_relevant_context()
        
        summary_parts = []
        
        # Add character context
        if self.character_state:
            char_info = []
            for char, state in self.character_state.items():
                char_summary = f"{char}: {state.get('emotional_state', 'neutral')}"
                char_info.append(char_summary)
            summary_parts.append(f"Characters: {', '.join(char_info)}")
        
        # Add world context
        if self.world_state:
            location = self.world_state.get('current_location', 'Unknown')
            situation = self.world_state.get('current_situation', 'Ongoing')
            summary_parts.append(f"Setting: {location}, Situation: {situation}")
        
        # Add recent events
        if self.story_events:
            recent_event = self.story_events[-1]
            summary_parts.append(f"Latest: {recent_event['description']}")
        
        return " | ".join(summary_parts) if summary_parts else "New story beginning"
    
    def clear_memory(self):
        """Clear all memory (for starting new stories)."""
        self.conversation_memory.clear()
        self.story_summary_memory.clear()
        self.character_state.clear()
        self.world_state.clear()
        self.story_events.clear()


class StoryConsistencyChecker:
    """Checks and maintains story consistency across interactions."""
    
    def __init__(self, llm):
        self.llm = llm
        
    def check_consistency(self, new_content: str, existing_context: Dict) -> Dict[str, Any]:
        """Check if new content is consistent with existing story."""
        
        # Extract key elements from new content
        characters_mentioned = self._extract_characters(new_content)
        events_mentioned = self._extract_events(new_content)
        
        # Check against existing context
        consistency_issues = []
        
        # Check character consistency
        for char in characters_mentioned:
            if char in existing_context.get("character_states", {}):
                issues = self._check_character_consistency(char, new_content, existing_context)
                consistency_issues.extend(issues)
        
        # Check timeline consistency
        timeline_issues = self._check_timeline_consistency(new_content, existing_context)
        consistency_issues.extend(timeline_issues)
        
        return {
            "is_consistent": len(consistency_issues) == 0,
            "issues": consistency_issues,
            "suggestions": self._generate_fix_suggestions(consistency_issues)
        }
    
    def _extract_characters(self, text: str) -> List[str]:
        """Extract character names from text."""
        # Simple implementation - could be enhanced with NLP
        words = text.split()
        potential_names = [word for word in words if word[0].isupper() and len(word) > 2]
        return list(set(potential_names))
    
    def _extract_events(self, text: str) -> List[str]:
        """Extract significant events from text."""
        # Simple implementation - could be enhanced with event detection
        event_keywords = ["arrived", "left", "decided", "discovered", "met", "called", "went"]
        events = []
        
        sentences = text.split('.')
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in event_keywords):
                events.append(sentence.strip())
        
        return events
    
    def _check_character_consistency(self, character: str, new_content: str, 
                                   existing_context: Dict) -> List[str]:
        """Check if character portrayal is consistent."""
        issues = []
        
        char_state = existing_context.get("character_states", {}).get(character, {})
        
        # Simple checks - could be enhanced with sentiment analysis
        if "emotional_state" in char_state:
            prev_emotion = char_state["emotional_state"]
            if "happy" in prev_emotion and "sad" in new_content.lower():
                issues.append(f"Character {character} emotion inconsistency: was {prev_emotion}")
        
        return issues
    
    def _check_timeline_consistency(self, new_content: str, existing_context: Dict) -> List[str]:
        """Check timeline and event sequence consistency."""
        issues = []
        
        # Check for contradictory time references
        time_words = ["yesterday", "today", "tomorrow", "last week", "next month"]
        content_lower = new_content.lower()
        
        for time_word in time_words:
            if time_word in content_lower:
                # Could add more sophisticated timeline tracking
                pass
        
        return issues
    
    def _generate_fix_suggestions(self, issues: List[str]) -> List[str]:
        """Generate suggestions to fix consistency issues."""
        suggestions = []
        
        for issue in issues:
            if "emotion inconsistency" in issue:
                suggestions.append("Add a transition explaining the character's emotional change")
            elif "timeline" in issue:
                suggestions.append("Clarify the time sequence or adjust temporal references")
            else:
                suggestions.append("Review and revise for narrative consistency")
        
        return suggestions
