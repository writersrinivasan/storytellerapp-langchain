"""
Testing suite for the LangChain Storyteller application.
Includes unit tests and integration tests for all components.
"""

import unittest
import sqlite3
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
import json
from datetime import datetime

# Import our modules
from storyteller_engine import StorytellerEngine
from memory_system import PersonalizationEngine, EnhancedMemorySystem, StoryConsistencyChecker
from advanced_prompts import StorytellerPrompts


class TestStorytellerEngine(unittest.TestCase):
    """Test the main storyteller engine."""
    
    def setUp(self):
        """Set up test environment."""
        # Create temporary database
        self.test_db = tempfile.NamedTemporaryFile(delete=False)
        self.test_db.close()
        
        # Mock OpenAI API
        with patch('storyteller_engine.ChatOpenAI') as mock_llm:
            mock_llm.return_value = Mock()
            self.engine = StorytellerEngine("test_api_key")
            # Replace the database connection with our test database
            self.engine.conn = sqlite3.connect(self.test_db.name)
            self.engine._init_database()
    
    def tearDown(self):
        """Clean up test environment."""
        self.engine.conn.close()
        os.unlink(self.test_db.name)
    
    def test_database_initialization(self):
        """Test that database tables are created correctly."""
        cursor = self.engine.conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        self.assertIn('story_sessions', tables)
        self.assertIn('story_choices', tables)
    
    def test_save_and_load_session(self):
        """Test saving and loading story sessions."""
        session_id = "test_session_123"
        user_preferences = {"theme": "Career Transition", "mood": "Thoughtful"}
        story_content = "Test story content"
        
        # Save session
        self.engine.save_session(session_id, user_preferences, story_content)
        
        # Load session
        loaded_session = self.engine.load_session(session_id)
        
        self.assertIsNotNone(loaded_session)
        self.assertEqual(loaded_session["user_preferences"], user_preferences)
        self.assertEqual(loaded_session["story_content"], story_content)
    
    def test_get_story_themes(self):
        """Test that story themes are returned."""
        themes = self.engine.get_story_themes()
        
        self.assertIsInstance(themes, list)
        self.assertGreater(len(themes), 0)
        self.assertIn("Career Transition & Purpose", themes)
    
    def test_parse_story_response(self):
        """Test parsing LLM responses into story and choices."""
        response = """
        STORY: This is a test story about a character making decisions.
        
        CHOICES:
        A) Choose the emotional path
        B) Choose the practical path  
        C) Choose the adventurous path
        """
        
        parsed = self.engine._parse_story_response(response)
        
        self.assertIn("story", parsed)
        self.assertIn("choices", parsed)
        self.assertEqual(len(parsed["choices"]), 3)
        self.assertEqual(parsed["choices"][0], "Choose the emotional path")
    
    @patch('storyteller_engine.LLMChain')
    def test_generate_story_start(self, mock_chain):
        """Test story generation with mocked LLM."""
        # Mock the chain response
        mock_chain_instance = Mock()
        mock_chain_instance.run.return_value = """
        STORY: Sarah stared at her resignation letter, wondering if she was making the biggest mistake of her life.
        
        CHOICES:
        A) Submit the resignation immediately
        B) Schedule a meeting with her boss first
        C) Take a week to think it over
        """
        mock_chain.return_value = mock_chain_instance
        
        # Replace the chain
        self.engine.story_chain = mock_chain_instance
        
        user_preferences = {
            "theme": "Career Transition & Purpose",
            "mood": "Contemplative & Thoughtful",
            "character_type": "Accomplished Professional",
            "setting_preference": "Contemporary Urban",
            "user_age_group": "Late 30s (36-40)"
        }
        
        result = self.engine.generate_story_start(user_preferences)
        
        self.assertIn("story", result)
        self.assertIn("choices", result)
        self.assertIn("Sarah", result["story"])


class TestPersonalizationEngine(unittest.TestCase):
    """Test the personalization engine."""
    
    def setUp(self):
        """Set up test environment."""
        self.test_db = tempfile.NamedTemporaryFile(delete=False)
        self.test_db.close()
        self.conn = sqlite3.connect(self.test_db.name)
        self.personalization = PersonalizationEngine(self.conn)
    
    def tearDown(self):
        """Clean up test environment."""
        self.conn.close()
        os.unlink(self.test_db.name)
    
    def test_categorize_choices(self):
        """Test choice categorization."""
        choices = [
            "Talk to my family about my feelings",
            "Make a practical business plan", 
            "Take a bold risk and start over"
        ]
        
        categories = self.personalization._categorize_choices(choices)
        
        self.assertIn("emotional", categories)
        self.assertIn("practical", categories)
        self.assertIn("adventurous", categories)
    
    def test_update_user_preferences(self):
        """Test updating user preferences."""
        user_id = "test_user"
        story_choices = ["Talk about feelings", "Make a plan", "Take a risk"]
        
        self.personalization.update_user_preferences(user_id, story_choices, 4)
        
        # Check that data was saved
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM choice_patterns WHERE user_id = ?", (user_id,))
        patterns = cursor.fetchall()
        
        self.assertGreater(len(patterns), 0)
    
    def test_get_personalized_recommendations(self):
        """Test getting personalized recommendations."""
        user_id = "test_user"
        
        # First, add some preference data
        self.personalization.update_user_preferences(
            user_id, 
            ["emotional choice", "family decision"], 
            5
        )
        
        recommendations = self.personalization.get_personalized_recommendations(user_id)
        
        self.assertIn("recommended_themes", recommendations)
        self.assertIn("recommended_mood", recommendations)
        self.assertIn("confidence", recommendations)


class TestEnhancedMemorySystem(unittest.TestCase):
    """Test the enhanced memory system."""
    
    def setUp(self):
        """Set up test environment."""
        # Mock LLM for memory system
        self.mock_llm = Mock()
        self.memory_system = EnhancedMemorySystem(self.mock_llm)
    
    def test_add_story_event(self):
        """Test adding story events."""
        self.memory_system.add_story_event(
            "character_decision",
            "Sarah decided to quit her job",
            ["Sarah"],
            ["Career change", "Financial uncertainty"]
        )
        
        self.assertEqual(len(self.memory_system.story_events), 1)
        self.assertEqual(self.memory_system.story_events[0]["type"], "character_decision")
    
    def test_update_character_state(self):
        """Test updating character state."""
        self.memory_system.update_character_state(
            "Sarah",
            {"emotional_state": "anxious", "location": "office"}
        )
        
        self.assertIn("Sarah", self.memory_system.character_state)
        self.assertEqual(self.memory_system.character_state["Sarah"]["emotional_state"], "anxious")
    
    def test_generate_context_summary(self):
        """Test context summary generation."""
        # Add some context
        self.memory_system.update_character_state("Sarah", {"emotional_state": "conflicted"})
        self.memory_system.update_world_state("Office", "Career decision", "Present day")
        self.memory_system.add_story_event("decision", "Considering resignation", ["Sarah"], [])
        
        summary = self.memory_system.generate_context_summary()
        
        self.assertIsInstance(summary, str)
        self.assertIn("Sarah", summary)


class TestStorytellerPrompts(unittest.TestCase):
    """Test the prompt templates."""
    
    def test_character_development_prompt(self):
        """Test character development prompt template."""
        prompt = StorytellerPrompts.get_character_development_prompt()
        
        formatted = prompt.format(
            character_type="Accomplished Professional",
            theme="Career Transition",
            setting="Urban Office"
        )
        
        self.assertIn("30-50", formatted)
        self.assertIn("Career Transition", formatted)
        self.assertIn("Accomplished Professional", formatted)
    
    def test_story_opening_prompt(self):
        """Test story opening prompt template."""
        prompt = StorytellerPrompts.get_story_opening_prompt()
        
        formatted = prompt.format(
            character="Sarah, 38, Marketing Director",
            theme="Career Transition",
            mood="Contemplative",
            setting="Urban Office",
            user_age_group="Late 30s"
        )
        
        self.assertIn("Sarah", formatted)
        self.assertIn("350-400 words", formatted)
        self.assertIn("CHOICES:", formatted)
    
    def test_choice_generation_prompt(self):
        """Test choice generation prompt template."""
        prompt = StorytellerPrompts.get_choice_generation_prompt()
        
        formatted = prompt.format(
            current_situation="Character at crossroads",
            character_state="Uncertain and anxious",
            available_options="Stay or leave job"
        )
        
        self.assertIn("3 meaningful choices", formatted)
        self.assertIn("crossroads", formatted)


class TestStoryConsistencyChecker(unittest.TestCase):
    """Test the story consistency checker."""
    
    def setUp(self):
        """Set up test environment."""
        self.mock_llm = Mock()
        self.checker = StoryConsistencyChecker(self.mock_llm)
    
    def test_extract_characters(self):
        """Test character name extraction."""
        text = "Sarah walked into the office and greeted John at the reception desk."
        
        characters = self.checker._extract_characters(text)
        
        self.assertIn("Sarah", characters)
        self.assertIn("John", characters)
    
    def test_extract_events(self):
        """Test event extraction."""
        text = "Sarah decided to quit her job. She went to her boss's office and submitted her resignation."
        
        events = self.checker._extract_events(text)
        
        self.assertGreater(len(events), 0)
        self.assertTrue(any("decided" in event for event in events))
    
    def test_check_consistency(self):
        """Test consistency checking."""
        new_content = "Sarah felt happy about her decision to leave."
        existing_context = {
            "character_states": {
                "Sarah": {"emotional_state": "sad"}
            }
        }
        
        result = self.checker.check_consistency(new_content, existing_context)
        
        self.assertIn("is_consistent", result)
        self.assertIn("issues", result)
        self.assertIn("suggestions", result)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def setUp(self):
        """Set up integration test environment."""
        self.test_db = tempfile.NamedTemporaryFile(delete=False)
        self.test_db.close()
        
        # Mock the LLM components
        with patch('storyteller_engine.ChatOpenAI') as mock_llm:
            mock_llm.return_value = Mock()
            self.engine = StorytellerEngine("test_api_key")
            self.engine.conn = sqlite3.connect(self.test_db.name)
            self.engine._init_database()
    
    def tearDown(self):
        """Clean up integration test environment."""
        self.engine.conn.close()
        os.unlink(self.test_db.name)
    
    @patch('storyteller_engine.LLMChain')
    def test_full_story_workflow(self, mock_chain):
        """Test a complete story generation workflow."""
        # Mock chain responses
        mock_chain_instance = Mock()
        
        # Initial story response
        initial_response = """
        STORY: Sarah Chen sat in her corner office, staring at the resignation letter she'd written and rewritten a dozen times.
        
        CHOICES:
        A) Submit the resignation today
        B) Talk to her mentor first
        C) Take a sabbatical instead
        """
        
        # Continuation response
        continuation_response = """
        STORY: Sarah picked up her phone and dialed her mentor's number, knowing she needed guidance before making this life-changing decision.
        
        CHOICES:
        A) Ask for career advice
        B) Discuss personal fulfillment
        C) Explore other opportunities
        """
        
        mock_chain_instance.run.side_effect = [initial_response, continuation_response]
        mock_chain.return_value = mock_chain_instance
        
        # Replace chains
        self.engine.story_chain = mock_chain_instance
        self.engine.continuation_chain = mock_chain_instance
        
        # Test initial story generation
        user_preferences = {
            "theme": "Career Transition & Purpose",
            "mood": "Contemplative & Thoughtful",
            "character_type": "Accomplished Professional",
            "setting_preference": "Contemporary Urban",
            "user_age_group": "Late 30s (36-40)"
        }
        
        initial_story = self.engine.generate_story_start(user_preferences)
        
        self.assertIn("story", initial_story)
        self.assertIn("choices", initial_story)
        self.assertIn("Sarah", initial_story["story"])
        
        # Test story continuation
        user_choice = "Talk to her mentor first"
        continued_story = self.engine.continue_story(user_choice, initial_story["story"])
        
        self.assertIn("story", continued_story)
        self.assertIn("choices", continued_story)
        self.assertIn("mentor", continued_story["story"])


def run_all_tests():
    """Run all tests and return results."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestStorytellerEngine,
        TestPersonalizationEngine,
        TestEnhancedMemorySystem,
        TestStorytellerPrompts,
        TestStoryConsistencyChecker,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = loader.loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    # Run tests if this file is executed directly
    import sys
    
    print("Running LangChain Storyteller Test Suite...")
    print("=" * 50)
    
    result = run_all_tests()
    
    print("\n" + "=" * 50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
