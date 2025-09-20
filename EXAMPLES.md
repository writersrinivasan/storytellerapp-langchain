# LangChain Interactive Storyteller - Example Configurations

This file provides example configurations and sample usage for the storyteller application.

## Example User Preferences

### Professional in Transition (Age 35-40)
```json
{
  "theme": "Career Transition & Purpose",
  "mood": "Contemplative & Thoughtful",
  "character_type": "Accomplished Professional", 
  "setting_preference": "Contemporary Urban",
  "user_age_group": "Late 30s (36-40)"
}
```

### Parent Seeking Balance (Age 40-45)
```json
{
  "theme": "Family Dynamics & Legacy",
  "mood": "Emotional & Heartfelt",
  "character_type": "Parent/Family Person",
  "setting_preference": "Suburban Life", 
  "user_age_group": "Early 40s (41-45)"
}
```

### Midlife Adventurer (Age 45-50)
```json
{
  "theme": "Midlife Adventure & Discovery",
  "mood": "Adventurous & Exciting",
  "character_type": "Adventurous Traveler",
  "setting_preference": "International/Travel",
  "user_age_group": "Late 40s (46-50)"
}
```

## Sample Story Outputs

### Example 1: Career Transition Story

**Opening:**
"Sarah Chen stared at the email that would change everything. The subject line read 'Congratulations - VP of Innovation,' but her cursor hovered over the 'Delete' button. At 38, she had climbed every rung of the corporate ladder she'd dreamed of since business school. So why did success feel like a cage?

The corner office overlooked downtown Seattle, its floor-to-ceiling windows reflecting her conflicted expression. Twenty years ago, fresh out of Stanford MBA, she would have killed for this opportunity. Now, with her daughter starting middle school and her marriage feeling like a business partnership, the promotion felt like another chain.

Her phone buzzed with a text from Marcus, her old college roommate who'd left law to open a craft brewery in Portland: 'Life's too short for other people's dreams, Chen.' The timing felt cosmic—or mocking.

Outside, the lunch crowd hurried past, everyone rushing toward their own definitions of success. Sarah thought about her daughter asking last week, 'Mom, when you were young, what did you want to be when you grew up?' The question had haunted her for days because she couldn't remember ever wanting to be anything other than what others expected her to become."

**Choices:**
A) Accept the promotion and find ways to make it more meaningful
B) Decline and explore starting her own consulting firm
C) Take a sabbatical to figure out what truly fulfills her

### Example 2: Family Dynamics Story

**Opening:**
"The call came at 2:47 AM, the way bad news always does. David fumbled for his phone, already knowing it would be about his father. At 42, he'd been expecting this moment for months, watching his once-invincible dad shrink into hospital beds and doctor's offices.

'He's stable,' his sister Emma said, her voice hoarse with exhaustion, 'but the doctors want to discuss... options.' The word hung between them like a bridge neither wanted to cross. Options meant decisions about Dad's care, about moving him from the house he'd lived in for thirty-five years, about becoming the parent to your parent.

David sat on the edge of his bed, careful not to wake Rebecca, and stared at the family photo on his nightstand. His own kids, 8 and 12, smiled back at him with the same eyes as their grandfather. How do you explain to children that Superman gets older, that even the strongest people eventually need help buttoning their shirts?

The drive to Portland would take four hours, four hours to figure out how to be the man his father had raised him to be. His phone lit up with missed calls from work—the Henderson project deadline was tomorrow, the promotion committee met this week. Life doesn't pause for family crises, he'd learned, but sometimes family crises force you to pause anyway."

**Choices:**
A) Take extended leave to manage Dad's care personally
B) Research assisted living facilities and professional care options
C) Move Dad in with your family despite the challenges

## API Usage Examples

### Starting a New Story (cURL)
```bash
curl -X POST "http://localhost:8000/api/story/start" \
  -H "Content-Type: application/json" \
  -d '{
    "preferences": {
      "theme": "Career Transition & Purpose",
      "mood": "Contemplative & Thoughtful", 
      "character_type": "Accomplished Professional",
      "setting_preference": "Contemporary Urban",
      "user_age_group": "Late 30s (36-40)"
    }
  }'
```

### Continuing a Story (cURL)
```bash
curl -X POST "http://localhost:8000/api/story/continue" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "user_choice": "Accept the promotion and find ways to make it more meaningful",
    "previous_story": "Previous story content here..."
  }'
```

### Python API Client Example
```python
import requests
import json

class StorytellerClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.session_id = None
    
    def start_story(self, preferences):
        response = requests.post(
            f"{self.base_url}/api/story/start",
            json={"preferences": preferences}
        )
        data = response.json()
        self.session_id = data["session_id"]
        return data
    
    def continue_story(self, choice, previous_story):
        response = requests.post(
            f"{self.base_url}/api/story/continue",
            json={
                "session_id": self.session_id,
                "user_choice": choice,
                "previous_story": previous_story
            }
        )
        return response.json()

# Usage
client = StorytellerClient()
preferences = {
    "theme": "Career Transition & Purpose",
    "mood": "Contemplative & Thoughtful",
    "character_type": "Accomplished Professional",
    "setting_preference": "Contemporary Urban", 
    "user_age_group": "Late 30s (36-40)"
}

story = client.start_story(preferences)
print(story["story"])
for i, choice in enumerate(story["choices"]):
    print(f"{i+1}. {choice}")
```

## Advanced Customization Examples

### Custom Prompt Template
```python
from advanced_prompts import StorytellerPrompts

# Create custom character for specific scenario
custom_character_prompt = """
Create a character dealing with divorce and co-parenting:

Character should be:
- Age 35-45
- Recently divorced or going through divorce
- Has children (age 8-16)
- Professional but struggling with work-life balance
- Dealing with loneliness and rediscovering identity
- Financial concerns about single-income household
- Navigating dating again or choosing to focus on self/kids

Background should include:
- Marriage duration and reason for split
- Career impact of divorce proceedings
- Relationship with ex-spouse (amicable/difficult)
- Support system (friends, family, therapy)
- Personal growth areas and strengths discovered
"""

# Use in story generation
story_data = storyteller_engine.character_chain.run(
    character_description=custom_character_prompt,
    story_context="Contemporary suburban setting, autumn season"
)
```

### Memory System Configuration
```python
from memory_system import EnhancedMemorySystem

# Configure memory for longer stories
memory_system = EnhancedMemorySystem(
    llm=your_llm,
    max_memory_length=3000  # Longer context for complex narratives
)

# Track specific themes
memory_system.update_character_state("protagonist", {
    "emotional_state": "processing grief",
    "life_stage": "empty nest transition",
    "key_relationships": ["adult children", "aging parents", "new love interest"],
    "internal_conflicts": ["fear of being alone", "desire for independence"]
})

# Add story milestone
memory_system.add_story_event(
    "major_decision",
    "Protagonist decides to sell family home and travel",
    ["protagonist", "adult_daughter"],
    ["freedom vs security", "family dynamics shift", "new chapter begins"]
)
```

### Personalization Engine Setup
```python
from memory_system import PersonalizationEngine

# Initialize with user data
personalization = PersonalizationEngine(database_connection)

# Simulate user with specific preferences
user_id = "user_123"
story_choices = [
    "Talk to family about feelings",  # Emotional choice
    "Consider all practical options", # Practical choice  
    "Follow heart despite risks"      # Adventurous choice
]

# Update preferences
personalization.update_user_preferences(user_id, story_choices, rating=5)

# Get recommendations
recommendations = personalization.get_personalized_recommendations(user_id)
print(f"Recommended themes: {recommendations['recommended_themes']}")
print(f"Confidence: {recommendations['confidence']}")
```

## Cultural Context Examples

### 1990s References (Age 45-50)
- Technology: "dial-up internet," "pager buzzing," "CD collection"
- Events: "Y2K preparations," "dot-com boom," "9/11 impact on worldview"
- Culture: "Friends finale," "grunge music," "AOL chat rooms"

### 2000s References (Age 35-45)  
- Technology: "Facebook early days," "iPod playlists," "flip phone nostalgia"
- Events: "2008 recession career impact," "Obama election hope," "housing market crash"
- Culture: "Lost theories," "American Idol voting," "DVD collections"

### 2010s References (Age 30-40)
- Technology: "smartphone adoption," "social media evolution," "Netflix binge-watching"
- Events: "pandemic work-from-home," "political polarization," "climate awareness"
- Culture: "Game of Thrones discussions," "Marvel movie phases," "startup culture"

## Deployment Configuration Examples

### Docker Compose
```yaml
version: '3.8'
services:
  storyteller-app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
    
  storyteller-api:
    build: .
    command: uvicorn fastapi_app:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
```

### Environment Variables for Production
```bash
# Production settings
OPENAI_API_KEY=sk-your-production-key
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Database settings
DATABASE_URL=postgresql://user:pass@host:5432/storyteller
REDIS_URL=redis://localhost:6379

# LangSmith monitoring
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=your-langsmith-key
LANGCHAIN_PROJECT=storyteller-prod

# Security
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
```

This provides comprehensive examples for users to understand and customize the storyteller application for their specific needs.
