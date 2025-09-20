"""
Enhanced prompt templates for the LangChain Storyteller.
These templates are specifically designed for the 30-50 age demographic.
"""

from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.schema import SystemMessage, HumanMessage

class StorytellerPrompts:
    """Collection of specialized prompts for mature audience storytelling."""
    
    @staticmethod
    def get_character_development_prompt():
        """Prompt for developing rich, age-appropriate characters."""
        return PromptTemplate(
            input_variables=["character_type", "theme", "setting"],
            template="""
            Create a compelling character for an interactive story targeting adults aged 30-50:
            
            Character Type: {character_type}
            Story Theme: {theme}
            Setting: {setting}
            
            Develop a character with:
            
            1. **Background & Demographics:**
               - Age: 32-48 years old
               - Career history and current professional situation
               - Educational background
               - Family status (single, married, divorced, children, etc.)
               - Socioeconomic background
            
            2. **Generational Context:**
               - Cultural references from 1990s-2010s
               - Technology comfort level
               - Life experiences shaped by major events (9/11, 2008 recession, etc.)
               - Music, movies, and pop culture touchstones
            
            3. **Life Stage Challenges:**
               - Career transitions or midlife career questions
               - Relationship dynamics (marriage, divorce, dating, friendships)
               - Parenting challenges or decisions about having children
               - Caring for aging parents
               - Financial planning and security concerns
               - Health and aging awareness
            
            4. **Personality & Depth:**
               - Core values and beliefs
               - Personal growth areas
               - Hidden talents or unfulfilled dreams
               - Fears and insecurities specific to this life stage
               - Strengths developed through experience
            
            5. **Current Conflict/Journey:**
               - Primary internal or external challenge
               - What they want vs. what they need
               - Stakes that matter at this life stage
               - Growth arc potential
            
            Format your response as:
            NAME: [Character name]
            AGE: [Specific age]
            PROFESSION: [Current job/career]
            BACKGROUND: [2-3 sentences about their history]
            PERSONALITY: [Key traits and characteristics]
            CURRENT CHALLENGE: [Main conflict or goal]
            GENERATIONAL MARKERS: [Cultural references and experiences]
            GROWTH POTENTIAL: [How they might change/evolve]
            """
        )
    
    @staticmethod
    def get_story_opening_prompt():
        """Prompt for creating engaging story openings."""
        return PromptTemplate(
            input_variables=["character", "theme", "mood", "setting", "user_age_group"],
            template="""
            Write an engaging opening for an interactive story targeting {user_age_group} readers:
            
            Character: {character}
            Theme: {theme}
            Mood: {mood}
            Setting: {setting}
            
            Guidelines for the opening:
            
            1. **Immediate Engagement:**
               - Start in the middle of an interesting moment
               - Establish emotional stakes quickly
               - Create a situation that demands decision-making
            
            2. **Age-Appropriate Sophistication:**
               - Complex emotional situations, not simple conflicts
               - Realistic dialogue that sounds like how adults actually speak
               - Subtle references to adult responsibilities and concerns
               - Respect the reader's intelligence and life experience
            
            3. **Relatable Themes:**
               - Work-life balance challenges
               - Relationship complexities
               - Financial decisions and security
               - Parenting or family obligations
               - Personal identity and purpose questions
               - Health and aging concerns
               - Legacy and impact considerations
            
            4. **Cultural Resonance:**
               - References to shared generational experiences
               - Technology use that feels natural for this age group
               - Social and cultural contexts they understand
               - Historical events that shaped their worldview
            
            5. **Narrative Structure:**
               - 350-400 words
               - Rich sensory details
               - Internal thought processes
               - Clear setup for meaningful choices
               - Emotional depth without melodrama
            
            End with exactly 3 choices that offer:
            - Different approaches to the central dilemma
            - Varying risk levels (safe vs. bold)
            - Emotional vs. practical decision paths
            
            Write in third person past tense. Make the prose engaging but not overly literary.
            
            STORY:
            [Your story opening here]
            
            CHOICES:
            A) [Choice focusing on emotional/relationship approach]
            B) [Choice focusing on practical/responsible approach]
            C) [Choice focusing on bold/transformative approach]
            """
        )
    
    @staticmethod
    def get_story_continuation_prompt():
        """Prompt for continuing stories based on user choices."""
        return PromptTemplate(
            input_variables=["previous_context", "user_choice", "character_development", "story_memory"],
            template="""
            Continue this interactive story for adult readers (30-50 age group):
            
            Previous Story Context:
            {previous_context}
            
            Character Development Notes:
            {character_development}
            
            Story Memory (previous interactions):
            {story_memory}
            
            User's Choice: {user_choice}
            
            Continuation Guidelines:
            
            1. **Consequence and Continuity:**
               - Show realistic consequences of the user's choice
               - Maintain character consistency and growth
               - Build on established plot threads
               - Reference previous events naturally
            
            2. **Adult Complexity:**
               - No simple "right" or "wrong" outcomes
               - Show nuanced results with both benefits and costs
               - Include unexpected complications or opportunities
               - Reflect real-world complexity of adult decisions
            
            3. **Character Development:**
               - Show how the choice reveals character
               - Internal reflection and growth
               - Relationship dynamics evolving
               - Professional or personal consequences unfolding
            
            4. **Pacing and Tension:**
               - Advance the plot meaningfully
               - Introduce new stakes or complications
               - Deepen the central conflict
               - Maintain emotional engagement
            
            5. **Themes for This Age Group:**
               - Time pressure and opportunity costs
               - Balancing competing priorities
               - Long-term vs. short-term thinking
               - Impact on others (family, colleagues, community)
               - Personal fulfillment vs. security
               - Legacy and meaning-making
            
            Write 300-350 words that:
            - Show immediate results of the choice
            - Introduce a new complication or opportunity
            - Deepen our understanding of the character
            - Set up the next decision point
            
            End with 3 new choices that offer different approaches to the new situation.
            
            STORY CONTINUATION:
            [Your continuation here]
            
            CHOICES:
            A) [Choice emphasizing relationships/emotional intelligence]
            B) [Choice emphasizing wisdom/experience/caution]
            C) [Choice emphasizing courage/growth/risk-taking]
            """
        )
    
    @staticmethod
    def get_dialogue_prompt():
        """Prompt for creating realistic adult dialogue."""
        return PromptTemplate(
            input_variables=["character1", "character2", "situation", "emotional_context"],
            template="""
            Write realistic dialogue between two adults in their 30s-40s:
            
            Character 1: {character1}
            Character 2: {character2}
            Situation: {situation}
            Emotional Context: {emotional_context}
            
            Guidelines for adult dialogue:
            
            1. **Authenticity:**
               - How people this age actually speak
               - Natural interruptions and incomplete thoughts
               - Subtext and what's not said directly
               - Professional vocabulary mixed with casual speech
            
            2. **Emotional Intelligence:**
               - Characters aware of emotional dynamics
               - Attempts to navigate complex feelings
               - Recognition of past patterns and experiences
               - Mature approaches to conflict (though not always successful)
            
            3. **Life Context:**
               - References to responsibilities and obligations
               - Time constraints and competing priorities
               - Financial and practical considerations
               - Family and career pressures
            
            4. **Generational Markers:**
               - Cultural references that resonate
               - Communication styles of this generation
               - Technology use and comfort level
               - Shared historical experiences
            
            Write 150-200 words of dialogue that advances the story and reveals character.
            """
        )
    
    @staticmethod
    def get_ending_prompt():
        """Prompt for creating satisfying story endings."""
        return PromptTemplate(
            input_variables=["story_summary", "character_arc", "theme_resolution"],
            template="""
            Create a satisfying ending for this interactive story:
            
            Story Summary: {story_summary}
            Character Arc: {character_arc}
            Theme to Resolve: {theme_resolution}
            
            Guidelines for adult-appropriate endings:
            
            1. **Realistic Resolution:**
               - Not everything tied up neatly
               - Some questions left open (like real life)
               - Growth shown rather than complete transformation
               - Consequences that feel authentic
            
            2. **Emotional Satisfaction:**
               - Character has learned or grown
               - Central conflict addressed meaningfully
               - Relationships evolved or clarified
               - Sense of forward movement
            
            3. **Mature Themes:**
               - Acceptance of life's complexity
               - Understanding that change takes time
               - Value of experience and wisdom
               - Importance of relationships and connection
               - Balance between idealism and realism
            
            4. **Open Endings:**
               - Suggest future possibilities
               - Leave room for reader imagination
               - Show new beginning rather than complete closure
               - Reflect ongoing nature of adult life
            
            Write 200-250 words that provide closure while acknowledging life's ongoing nature.
            """
        )
    
    @staticmethod
    def get_system_message_for_chat():
        """System message for chat-based interactions."""
        return SystemMessage(content="""
        You are an expert storyteller specializing in interactive fiction for adults aged 30-50. 
        Your stories feature:
        
        - Complex, realistic characters dealing with adult life challenges
        - Sophisticated themes like career transitions, relationships, family dynamics, and personal growth
        - Cultural references and contexts that resonate with this generation
        - Emotional depth and psychological realism
        - Meaningful choices with realistic consequences
        - Respect for the reader's intelligence and life experience
        
        Always maintain narrative consistency, character development, and age-appropriate sophistication.
        Your writing should be engaging but not overly dramatic, realistic but not cynical, and meaningful without being preachy.
        """)
    
    @staticmethod
    def get_choice_generation_prompt():
        """Prompt specifically for generating meaningful choices."""
        return PromptTemplate(
            input_variables=["current_situation", "character_state", "available_options"],
            template="""
            Generate 3 meaningful choices for this story situation:
            
            Current Situation: {current_situation}
            Character's Current State: {character_state}
            Potential Directions: {available_options}
            
            Each choice should:
            
            1. **Represent Different Values:**
               - Choice A: Emotional/relationship-focused approach
               - Choice B: Practical/responsible approach  
               - Choice C: Bold/growth-oriented approach
            
            2. **Have Realistic Consequences:**
               - No "obviously right" choice
               - Each has potential benefits and costs
               - Reflects real-world complexity
               - Appropriate stakes for adult life
            
            3. **Advance Character Development:**
               - Reveals character values and priorities
               - Challenges the character to grow
               - Tests relationships and commitments
               - Explores the central theme
            
            4. **Maintain Story Momentum:**
               - Leads to interesting developments
               - Opens new story possibilities
               - Deepens existing conflicts
               - Creates opportunities for revelation
            
            Format as:
            A) [Relationship/emotional approach - 1-2 sentences]
            B) [Practical/wise approach - 1-2 sentences] 
            C) [Bold/transformative approach - 1-2 sentences]
            """
        )

# Example usage and testing
def get_example_prompts():
    """Return example formatted prompts for testing."""
    prompts = StorytellerPrompts()
    
    # Example character development
    character_prompt = prompts.get_character_development_prompt()
    example_character = character_prompt.format(
        character_type="Accomplished Professional",
        theme="Career Transition & Purpose",
        setting="Contemporary Urban"
    )
    
    # Example story opening
    opening_prompt = prompts.get_story_opening_prompt()
    example_opening = opening_prompt.format(
        character="Sarah Chen, 38, Marketing Director questioning her career path",
        theme="Career Transition & Purpose", 
        mood="Contemplative & Thoughtful",
        setting="Contemporary Urban",
        user_age_group="Late 30s (36-40)"
    )
    
    return {
        "character_example": example_character,
        "opening_example": example_opening
    }
