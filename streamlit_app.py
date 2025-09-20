"""
Streamlit web interface for the LangChain Storyteller App.
Provides an interactive UI for users to create and interact with personalized stories.
"""

import streamlit as st
import os
from dotenv import load_dotenv
import uuid
from storyteller_engine import StorytellerEngine
import json

# Load environment variables
load_dotenv()

# Configure Streamlit page
st.set_page_config(
    page_title="LangChain Interactive Storyteller",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E4057;
        text-align: center;
        margin-bottom: 2rem;
    }
    .story-text {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #4CAF50;
        font-size: 1.1rem;
        line-height: 1.6;
        margin: 1rem 0;
    }
    .choice-button {
        margin: 0.5rem 0;
        width: 100%;
    }
    .sidebar-section {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .story-stats {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'story_engine' not in st.session_state:
        openai_api_key = os.getenv('OPENAI_API_KEY')
        if not openai_api_key:
            st.error("Please set OPENAI_API_KEY in your .env file")
            st.stop()
        st.session_state.story_engine = StorytellerEngine(openai_api_key)
    
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    
    if 'story_content' not in st.session_state:
        st.session_state.story_content = ""
    
    if 'current_choices' not in st.session_state:
        st.session_state.current_choices = []
    
    if 'story_history' not in st.session_state:
        st.session_state.story_history = []
    
    if 'user_preferences' not in st.session_state:
        st.session_state.user_preferences = {}

def show_header():
    """Display the main header and introduction."""
    st.markdown('<h1 class="main-header">📚 LangChain Interactive Storyteller</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem; color: #555;">
        <h3>Personalized Interactive Stories for Adults 30-50</h3>
        <p>Experience sophisticated narratives that resonate with your life stage, featuring themes of 
        career growth, relationships, family dynamics, and personal discovery.</p>
    </div>
    """, unsafe_allow_html=True)

def show_sidebar():
    """Display sidebar with user preferences and controls."""
    with st.sidebar:
        st.markdown("## 🎛️ Story Preferences")
        
        # Story configuration section
        with st.expander("📝 Story Configuration", expanded=True):
            theme = st.selectbox(
                "Story Theme",
                st.session_state.story_engine.get_story_themes(),
                help="Choose a theme that resonates with your current interests"
            )
            
            mood = st.selectbox(
                "Story Mood",
                st.session_state.story_engine.get_mood_options(),
                help="Set the emotional tone for your story"
            )
            
            character_type = st.selectbox(
                "Main Character Type",
                st.session_state.story_engine.get_character_types(),
                help="Choose a character type you'd like to follow"
            )
            
            setting_preference = st.selectbox(
                "Setting Preference",
                ["Contemporary Urban", "Suburban Life", "Small Town", "International/Travel", 
                 "Historical Period", "Future/Sci-Fi", "Natural/Rural"],
                help="Where would you like your story to take place?"
            )
            
            user_age_group = st.selectbox(
                "Your Age Group",
                ["Early 30s (30-35)", "Late 30s (36-40)", "Early 40s (41-45)", "Late 40s (46-50)"],
                help="This helps tailor cultural references and themes"
            )
        
        # Store preferences
        st.session_state.user_preferences = {
            "theme": theme,
            "mood": mood,
            "character_type": character_type,
            "setting_preference": setting_preference,
            "user_age_group": user_age_group
        }
        
        # Action buttons
        st.markdown("## 🚀 Actions")
        
        if st.button("🎬 Start New Story", type="primary", use_container_width=True):
            start_new_story()
        
        if st.button("💾 Save Current Story", use_container_width=True):
            save_current_story()
        
        if st.button("📖 Load Saved Story", use_container_width=True):
            load_saved_story()
        
        # Story statistics
        if st.session_state.story_history:
            st.markdown("## 📊 Story Stats")
            st.markdown(f"**Chapters:** {len(st.session_state.story_history)}")
            st.markdown(f"**Words:** {sum(len(chapter.split()) for chapter in st.session_state.story_history)}")
            
            # Show story progression
            with st.expander("📈 Story Progression"):
                for i, chapter in enumerate(st.session_state.story_history, 1):
                    st.markdown(f"**Chapter {i}:** {chapter[:100]}...")

def start_new_story():
    """Generate a new story based on user preferences."""
    with st.spinner("🎭 Crafting your personalized story..."):
        try:
            # Generate story using the engine
            story_data = st.session_state.story_engine.generate_story_start(
                st.session_state.user_preferences
            )
            
            # Update session state
            st.session_state.story_content = story_data["story"]
            st.session_state.current_choices = story_data["choices"]
            st.session_state.story_history = [story_data["story"]]
            
            # Save session
            st.session_state.story_engine.save_session(
                st.session_state.session_id,
                st.session_state.user_preferences,
                json.dumps(st.session_state.story_history)
            )
            
            st.success("✨ Your story has been created!")
            st.rerun()
            
        except Exception as e:
            st.error(f"Error generating story: {str(e)}")

def continue_story(user_choice: str):
    """Continue the story based on user's choice."""
    with st.spinner("📝 Writing the next chapter..."):
        try:
            # Get previous story content
            previous_story = "\n\n".join(st.session_state.story_history)
            
            # Continue story using the engine
            story_data = st.session_state.story_engine.continue_story(
                user_choice, previous_story
            )
            
            # Update session state
            new_content = story_data["story"]
            st.session_state.story_content = new_content
            st.session_state.current_choices = story_data["choices"]
            st.session_state.story_history.append(new_content)
            
            # Save session
            st.session_state.story_engine.save_session(
                st.session_state.session_id,
                st.session_state.user_preferences,
                json.dumps(st.session_state.story_history)
            )
            
            st.rerun()
            
        except Exception as e:
            st.error(f"Error continuing story: {str(e)}")

def save_current_story():
    """Save the current story session."""
    if st.session_state.story_history:
        try:
            st.session_state.story_engine.save_session(
                st.session_state.session_id,
                st.session_state.user_preferences,
                json.dumps(st.session_state.story_history)
            )
            st.success(f"💾 Story saved! Session ID: {st.session_state.session_id[:8]}...")
        except Exception as e:
            st.error(f"Error saving story: {str(e)}")
    else:
        st.warning("No story to save. Start a new story first!")

def load_saved_story():
    """Load a previously saved story session."""
    session_id = st.text_input("Enter Session ID:", key="load_session_input")
    
    if st.button("Load Story", key="load_story_button"):
        try:
            session_data = st.session_state.story_engine.load_session(session_id)
            if session_data:
                st.session_state.story_history = json.loads(session_data["story_content"])
                st.session_state.user_preferences = session_data["user_preferences"]
                st.session_state.story_content = st.session_state.story_history[-1]
                st.session_state.session_id = session_id
                st.success("📖 Story loaded successfully!")
                st.rerun()
            else:
                st.error("Session not found!")
        except Exception as e:
            st.error(f"Error loading story: {str(e)}")

def show_main_content():
    """Display the main story content and interaction area."""
    if not st.session_state.story_content:
        # Welcome screen
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("""
            ## 🌟 Welcome to Your Personal Storyteller
            
            This AI-powered storytelling experience is designed specifically for adults in their 30s and 40s. 
            Our stories feature:
            
            - **Relatable Characters**: Protagonists dealing with real adult challenges
            - **Meaningful Themes**: Career transitions, relationships, family, personal growth
            - **Cultural Relevance**: References and contexts from your generation
            - **Interactive Choices**: Shape the narrative with meaningful decisions
            - **Sophisticated Writing**: Mature, engaging prose that respects your intelligence
            
            ### 🎯 How It Works
            
            1. **Configure Your Preferences** in the sidebar
            2. **Start a New Story** with themes that interest you
            3. **Make Choices** that shape the narrative direction
            4. **Experience** a personalized story that evolves with your decisions
            
            ---
            
            **Ready to begin?** Set your preferences in the sidebar and click "Start New Story"!
            """)
    else:
        # Display current story
        st.markdown('<div class="story-text">', unsafe_allow_html=True)
        st.markdown(st.session_state.story_content)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Display choices if available
        if st.session_state.current_choices:
            st.markdown("## 🎯 What happens next?")
            st.markdown("Choose your path forward:")
            
            # Create columns for choices
            if len(st.session_state.current_choices) == 3:
                col1, col2, col3 = st.columns(3)
                columns = [col1, col2, col3]
            else:
                columns = [st.columns(len(st.session_state.current_choices))[i] 
                          for i in range(len(st.session_state.current_choices))]
            
            for i, choice in enumerate(st.session_state.current_choices):
                with columns[i]:
                    if st.button(
                        f"**Option {chr(65+i)}:** {choice}", 
                        key=f"choice_{i}",
                        use_container_width=True,
                        type="secondary"
                    ):
                        continue_story(choice)
        
        # Story navigation
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Restart Story", use_container_width=True):
                st.session_state.story_content = ""
                st.session_state.current_choices = []
                st.session_state.story_history = []
                st.rerun()
        
        with col2:
            if len(st.session_state.story_history) > 1:
                if st.button("⬅️ Previous Chapter", use_container_width=True):
                    if len(st.session_state.story_history) > 1:
                        st.session_state.story_history.pop()
                        st.session_state.story_content = st.session_state.story_history[-1]
                        st.rerun()
        
        with col3:
            if st.button("📄 Export Story", use_container_width=True):
                export_story()

def export_story():
    """Export the current story as a downloadable text file."""
    if st.session_state.story_history:
        story_text = "\n\n" + "="*50 + "\n\n".join(st.session_state.story_history)
        
        # Add metadata
        metadata = f"""
LangChain Interactive Storyteller
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Theme: {st.session_state.user_preferences.get('theme', 'Unknown')}
Mood: {st.session_state.user_preferences.get('mood', 'Unknown')}
Character: {st.session_state.user_preferences.get('character_type', 'Unknown')}

{story_text}
        """
        
        st.download_button(
            label="💾 Download Story as Text File",
            data=metadata,
            file_name=f"interactive_story_{st.session_state.session_id[:8]}.txt",
            mime="text/plain"
        )

def main():
    """Main application function."""
    initialize_session_state()
    show_header()
    show_sidebar()
    show_main_content()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.9rem;">
        Powered by LangChain & OpenAI GPT-4 | Built for sophisticated storytelling experiences
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
