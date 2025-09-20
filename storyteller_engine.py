"""
Core storytelling engine using LangChain components.
This module handles story generation, memory management, and user interaction.
"""

from typing import Dict, List, Optional, Tuple
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.chains import LLMChain, ConversationChain
from langchain_openai import ChatOpenAI
from langchain.schema.runnable import RunnablePassthrough
from langchain.schema.output_parser import StrOutputParser
import json
import sqlite3
from datetime import datetime
import uuid


class StorytellerEngine:
    """
    Main storytelling engine that integrates LangChain components
    for generating age-appropriate interactive stories.
    """
    
    def __init__(self, openai_api_key: str):
        """Initialize the storytelling engine with LLM and memory components."""
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model="gpt-4-turbo-preview",  # Best for creative, coherent storytelling
            temperature=0.8,  # Higher creativity while maintaining coherence
            max_tokens=1000
        )
        
        # Memory for maintaining story continuity
        self.memory = ConversationBufferWindowMemory(
            k=10,  # Remember last 10 interactions
            return_messages=True,
            memory_key="chat_history"
        )
        
        # Initialize database for session persistence
        self._init_database()
        
        # Story generation prompts
        self._setup_prompts()
        
        # Story generation chain
        self._setup_chains()
    
    def _init_database(self):
        """Initialize SQLite database for storing user sessions and stories."""
        self.conn = sqlite3.connect('storyteller.db', check_same_thread=False)
        cursor = self.conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS story_sessions (
                session_id TEXT PRIMARY KEY,
                user_preferences TEXT,
                story_content TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS story_choices (
                choice_id TEXT PRIMARY KEY,
                session_id TEXT,
                choice_text TEXT,
                story_branch TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES story_sessions (session_id)
            )
        ''')
        
        self.conn.commit()
    
    def _setup_prompts(self):
        """Setup structured prompt templates for different story components."""
        
        # Initial story generation prompt
        self.story_starter_template = PromptTemplate(
            input_variables=["theme", "mood", "character_type", "setting_preference", "user_age_group"],
            template="""
            You are a master storyteller creating an engaging narrative for an adult audience aged 30-50.
            
            User Preferences:
            - Theme: {theme}
            - Mood: {mood}
            - Character Type: {character_type}
            - Setting Preference: {setting_preference}
            - Target Age Group: {user_age_group}
            
            Create an compelling opening for an interactive story that:
            1. Resonates with life experiences of 30-50 year olds (career challenges, relationships, family, personal growth)
            2. Incorporates relevant cultural references from the 1990s-2010s
            3. Features complex, relatable characters dealing with adult themes
            4. Sets up an intriguing situation that requires decision-making
            5. Maintains sophistication while being accessible
            
            The story should be 300-400 words and end with 3 meaningful choices that will significantly impact the narrative direction.
            
            Format your response as:
            STORY: [Your story opening]
            
            CHOICES:
            A) [First choice - focus on personal/emotional path]
            B) [Second choice - focus on practical/professional path] 
            C) [Third choice - focus on adventurous/unconventional path]
            """
        )
        
        # Story continuation prompt
        self.story_continuation_template = PromptTemplate(
            input_variables=["previous_story", "user_choice", "chat_history"],
            template="""
            You are continuing an interactive story for adults aged 30-50. 
            
            Previous Story Context:
            {previous_story}
            
            Conversation History:
            {chat_history}
            
            User's Choice: {user_choice}
            
            Continue the story based on the user's choice, ensuring:
            1. Logical progression from the previous events
            2. Meaningful consequences of the user's decision
            3. Rich character development and emotional depth
            4. Themes relevant to 30-50 age group (responsibility, purpose, relationships)
            5. Maintain narrative tension and engagement
            
            Write 250-350 words and provide 3 new choices that offer:
            - Different approaches to conflict resolution
            - Varying levels of risk vs. safety
            - Emotional vs. logical decision paths
            
            Format your response as:
            STORY: [Story continuation]
            
            CHOICES:
            A) [Choice emphasizing emotional intelligence/relationships]
            B) [Choice emphasizing practical wisdom/experience]
            C) [Choice emphasizing growth/change/risk-taking]
            """
        )
        
        # Character development prompt
        self.character_prompt = PromptTemplate(
            input_variables=["character_description", "story_context"],
            template="""
            Develop a rich character profile for an interactive story targeting adults 30-50:
            
            Initial Description: {character_description}
            Story Context: {story_context}
            
            Create a character with:
            1. Realistic background including career, relationships, family
            2. Age-appropriate motivations and conflicts
            3. Cultural touchstones from their generation
            4. Personal growth arc potential
            5. Relatable struggles (work-life balance, aging parents, career transitions, etc.)
            
            Provide: Name, Age, Background, Personality, Current Challenge, Hidden Strength
            """
        )
    
    def _setup_chains(self):
        """Setup LangChain chains for different story generation tasks."""
        
        # Story generation chain
        self.story_chain = LLMChain(
            llm=self.llm,
            prompt=self.story_starter_template,
            verbose=True
        )
        
        # Story continuation chain
        self.continuation_chain = LLMChain(
            llm=self.llm,
            prompt=self.story_continuation_template,
            verbose=True
        )
        
        # Character development chain
        self.character_chain = LLMChain(
            llm=self.llm,
            prompt=self.character_prompt,
            verbose=True
        )
    
    def generate_story_start(self, user_preferences: Dict) -> Dict:
        """
        Generate the opening of a new interactive story based on user preferences.
        
        Args:
            user_preferences: Dict containing theme, mood, character_type, etc.
            
        Returns:
            Dict with story text and choices
        """
        try:
            # Generate story using the chain
            result = self.story_chain.run(**user_preferences)
            
            # Parse the result
            story_data = self._parse_story_response(result)
            
            # Save to memory
            self.memory.save_context(
                {"input": f"Start story with preferences: {user_preferences}"},
                {"output": story_data["story"]}
            )
            
            return story_data
            
        except Exception as e:
            return {
                "story": f"Error generating story: {str(e)}",
                "choices": ["Try again", "Modify preferences", "Contact support"]
            }
    
    def continue_story(self, user_choice: str, previous_story: str) -> Dict:
        """
        Continue the story based on user's choice.
        
        Args:
            user_choice: The choice selected by the user
            previous_story: Previous story content for context
            
        Returns:
            Dict with continued story and new choices
        """
        try:
            # Get chat history for context
            chat_history = self.memory.load_memory_variables({})
            
            # Continue story using the chain
            result = self.continuation_chain.run(
                previous_story=previous_story,
                user_choice=user_choice,
                chat_history=chat_history.get("chat_history", "")
            )
            
            # Parse the result
            story_data = self._parse_story_response(result)
            
            # Save to memory
            self.memory.save_context(
                {"input": f"User chose: {user_choice}"},
                {"output": story_data["story"]}
            )
            
            return story_data
            
        except Exception as e:
            return {
                "story": f"Error continuing story: {str(e)}",
                "choices": ["Try again", "Go back", "Start new story"]
            }
    
    def _parse_story_response(self, response: str) -> Dict:
        """Parse LLM response into story and choices."""
        try:
            parts = response.split("CHOICES:")
            story = parts[0].replace("STORY:", "").strip()
            
            if len(parts) > 1:
                choices_text = parts[1].strip()
                choices = []
                for line in choices_text.split('\n'):
                    line = line.strip()
                    if line and (line.startswith('A)') or line.startswith('B)') or line.startswith('C)')):
                        choice = line[2:].strip()  # Remove A), B), C) prefix
                        choices.append(choice)
            else:
                choices = ["Continue", "Make a different choice", "End story"]
            
            return {
                "story": story,
                "choices": choices
            }
            
        except Exception as e:
            return {
                "story": response,
                "choices": ["Continue", "Try again", "Start over"]
            }
    
    def save_session(self, session_id: str, user_preferences: Dict, story_content: str):
        """Save story session to database."""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO story_sessions 
            (session_id, user_preferences, story_content, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            session_id,
            json.dumps(user_preferences),
            story_content,
            datetime.now(),
            datetime.now()
        ))
        
        self.conn.commit()
    
    def load_session(self, session_id: str) -> Optional[Dict]:
        """Load story session from database."""
        cursor = self.conn.cursor()
        
        cursor.execute('''
            SELECT user_preferences, story_content, created_at 
            FROM story_sessions 
            WHERE session_id = ?
        ''', (session_id,))
        
        result = cursor.fetchone()
        if result:
            return {
                "user_preferences": json.loads(result[0]),
                "story_content": result[1],
                "created_at": result[2]
            }
        return None
    
    def get_story_themes(self) -> List[str]:
        """Return available story themes for 30-50 age group."""
        return [
            "Career Transition & Purpose",
            "Midlife Adventure & Discovery", 
            "Family Dynamics & Legacy",
            "Romantic Relationships & Love",
            "Personal Growth & Healing",
            "Mystery & Suspense",
            "Historical Fiction",
            "Science Fiction & Future",
            "Nostalgia & Coming of Age",
            "Entrepreneurship & Innovation"
        ]
    
    def get_mood_options(self) -> List[str]:
        """Return available mood options."""
        return [
            "Contemplative & Thoughtful",
            "Adventurous & Exciting", 
            "Romantic & Emotional",
            "Mysterious & Intriguing",
            "Humorous & Light-hearted",
            "Dramatic & Intense",
            "Inspirational & Uplifting",
            "Nostalgic & Reflective"
        ]
    
    def get_character_types(self) -> List[str]:
        """Return available character types."""
        return [
            "Accomplished Professional",
            "Creative Artist/Writer",
            "Entrepreneur/Business Owner", 
            "Parent/Family Person",
            "Adventurous Traveler",
            "Intellectual/Academic",
            "Community Leader",
            "Recovering from Change"
        ]
