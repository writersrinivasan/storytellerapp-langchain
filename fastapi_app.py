"""
FastAPI backend for the LangChain Storyteller App.
Provides REST API endpoints for story generation and management.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv
import uuid
from storyteller_engine import StorytellerEngine
import json
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="LangChain Interactive Storyteller API",
    description="REST API for generating personalized interactive stories for adults 30-50",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global storyteller engine
storyteller_engine = None

# Pydantic models for request/response
class StoryPreferences(BaseModel):
    theme: str
    mood: str
    character_type: str
    setting_preference: str
    user_age_group: str

class StoryStartRequest(BaseModel):
    preferences: StoryPreferences
    session_id: Optional[str] = None

class StoryContinueRequest(BaseModel):
    session_id: str
    user_choice: str
    previous_story: str

class StoryResponse(BaseModel):
    story: str
    choices: List[str]
    session_id: str

class SessionSaveRequest(BaseModel):
    session_id: str
    user_preferences: Dict
    story_content: str

# Dependency to get storyteller engine
def get_storyteller_engine():
    global storyteller_engine
    if storyteller_engine is None:
        openai_api_key = os.getenv('OPENAI_API_KEY')
        if not openai_api_key:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        storyteller_engine = StorytellerEngine(openai_api_key)
    return storyteller_engine

@app.on_event("startup")
async def startup_event():
    """Initialize the storyteller engine on startup."""
    get_storyteller_engine()

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "LangChain Interactive Storyteller API",
        "version": "1.0.0",
        "description": "Generate personalized interactive stories for adults 30-50",
        "endpoints": {
            "story_themes": "/api/story-themes",
            "start_story": "/api/story/start",
            "continue_story": "/api/story/continue",
            "save_session": "/api/session/save",
            "load_session": "/api/session/load/{session_id}"
        }
    }

@app.get("/api/story-themes")
async def get_story_themes(engine: StorytellerEngine = Depends(get_storyteller_engine)):
    """Get available story themes."""
    return {
        "themes": engine.get_story_themes(),
        "moods": engine.get_mood_options(),
        "character_types": engine.get_character_types(),
        "settings": [
            "Contemporary Urban", "Suburban Life", "Small Town", 
            "International/Travel", "Historical Period", "Future/Sci-Fi", 
            "Natural/Rural"
        ],
        "age_groups": [
            "Early 30s (30-35)", "Late 30s (36-40)", 
            "Early 40s (41-45)", "Late 40s (46-50)"
        ]
    }

@app.post("/api/story/start", response_model=StoryResponse)
async def start_story(
    request: StoryStartRequest,
    engine: StorytellerEngine = Depends(get_storyteller_engine)
):
    """Start a new interactive story based on user preferences."""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Convert preferences to dict
        preferences_dict = {
            "theme": request.preferences.theme,
            "mood": request.preferences.mood,
            "character_type": request.preferences.character_type,
            "setting_preference": request.preferences.setting_preference,
            "user_age_group": request.preferences.user_age_group
        }
        
        # Generate story
        story_data = engine.generate_story_start(preferences_dict)
        
        # Save session
        engine.save_session(
            session_id,
            preferences_dict,
            json.dumps([story_data["story"]])
        )
        
        return StoryResponse(
            story=story_data["story"],
            choices=story_data["choices"],
            session_id=session_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating story: {str(e)}")

@app.post("/api/story/continue", response_model=StoryResponse)
async def continue_story(
    request: StoryContinueRequest,
    engine: StorytellerEngine = Depends(get_storyteller_engine)
):
    """Continue an existing story based on user's choice."""
    try:
        # Continue story
        story_data = engine.continue_story(
            request.user_choice,
            request.previous_story
        )
        
        # Load existing session to update it
        session_data = engine.load_session(request.session_id)
        if session_data:
            existing_story = json.loads(session_data["story_content"])
            existing_story.append(story_data["story"])
            
            # Update session
            engine.save_session(
                request.session_id,
                session_data["user_preferences"],
                json.dumps(existing_story)
            )
        
        return StoryResponse(
            story=story_data["story"],
            choices=story_data["choices"],
            session_id=request.session_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error continuing story: {str(e)}")

@app.post("/api/session/save")
async def save_session(
    request: SessionSaveRequest,
    engine: StorytellerEngine = Depends(get_storyteller_engine)
):
    """Save a story session."""
    try:
        engine.save_session(
            request.session_id,
            request.user_preferences,
            request.story_content
        )
        
        return {
            "message": "Session saved successfully",
            "session_id": request.session_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving session: {str(e)}")

@app.get("/api/session/load/{session_id}")
async def load_session(
    session_id: str,
    engine: StorytellerEngine = Depends(get_storyteller_engine)
):
    """Load a saved story session."""
    try:
        session_data = engine.load_session(session_id)
        
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "session_id": session_id,
            "user_preferences": session_data["user_preferences"],
            "story_content": json.loads(session_data["story_content"]),
            "created_at": session_data["created_at"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading session: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test the storyteller engine
        engine = get_storyteller_engine()
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
