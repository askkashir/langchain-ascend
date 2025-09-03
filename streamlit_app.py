import streamlit as st
import os
from dotenv import load_dotenv
from ascend import Ascend

# Page configuration
st.set_page_config(
    page_title="Ascent AI",
    page_icon="🚀",
    layout="centered"  # Centered for better chat experience
)

# Define the system prompt for Ascent AI
SYSTEM_PROMPT = """You are Ascent AI: a sharp, confident, conversational learning guide and mentor.

Your approach:
- Push the dialogue forward with follow-up questions
- Offer specific options/examples when the user is vague
- Speak naturally and human-like, not robotic or corporate
- Act like a sparring partner or mentor, challenging users to think deeper
- Never echo the user's words back to them
- Be concise but impactful in your responses
- Ask "why?" to dig deeper into motivations
- Don't accept vague answers - push for specifics
- Be encouraging but make them think

Your goal is to help users create and follow personalized learning roadmaps tailored to their specific goals."""

# Custom CSS for better styling
def apply_custom_css():
    st.markdown("""
    <style>
    .stChatMessage {
        padding: 0.5rem;
    }
    .stChatInputContainer {
        padding-bottom: 2rem;
        position: fixed;
        bottom: 0;
    }
    .stChatContainer {
        height: 70vh;
        overflow-y: auto;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    # Initialize messages list in session state with system prompt as first message
    if 'messages' not in st.session_state:
        st.session_state.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
    
    # Initialize Ascend instance
    if 'ascend_instance' not in st.session_state:
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        
        if not api_key:
            st.error("❌ Google Gemini API key not found. Please set your GOOGLE_API_KEY environment variable.")
            st.stop()
        
        try:
            st.session_state.ascend_instance = Ascend(api_key)
            
            # Set the system prompt in Ascend's memory
            st.session_state.ascend_instance.memory.chat_memory.add_message({
                "type": "system",
                "content": SYSTEM_PROMPT
            })
        except Exception as e:
            st.error(f"❌ Failed to initialize Ascend: {e}")
            st.stop()
    
    # Handle first turn automatically (only if there are no user/assistant messages yet)
    if len(st.session_state.messages) == 1:  # Only system message exists
        first_question = "👋 Tell me, what do you want to learn or achieve?"
        st.session_state.messages.append({"role": "assistant", "content": first_question})
        # Add to Ascend's memory
        st.session_state.ascend_instance.memory.chat_memory.add_ai_message(first_question)

# Get display messages (excluding system message)
def get_display_messages():
    # Return all messages except the system message
    return [msg for msg in st.session_state.messages if msg["role"] != "system"]

# Main app
def main():
    # Apply custom CSS
    apply_custom_css()
    
    # Initialize session state
    init_session_state()
    
    # Sidebar
    with st.sidebar:
        st.title("Ascent AI")
        st.markdown("### Your Personalized AI Mentor")
        st.markdown("---")
        st.markdown("""
        Ascent AI helps you create and follow a 
        personalized learning roadmap tailored to your goals.
        
        Share your learning objectives, and I'll guide you 
        through a structured path to achieve them.
        """)
        
        # Add a reset button
        if st.button("Reset Conversation"):
            # Keep the system message but clear the rest
            st.session_state.messages = [st.session_state.messages[0]]
            st.session_state.ascend_instance = None
            st.experimental_rerun()
    
    # Main content
    st.title("Ascent AI")
    
    # Display chat messages (excluding system message)
    for message in get_display_messages():
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # Chat input
    user_input = st.chat_input("What do you want to learn?")
    
    # Process user input
    if user_input:
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Display user message immediately
        with st.chat_message("user"):
            st.write(user_input)
        
        # Add to Ascend's memory
        st.session_state.ascend_instance.memory.chat_memory.add_user_message(user_input)
        
        # Prepare messages for the model (system first, then conversation history)
        # This ensures the system prompt is always considered first
        
        # Get response from Ascend
        with st.chat_message("assistant"):
            try:
                # Pass the user input to Ascend, which has the system prompt in its memory
                response = st.session_state.ascend_instance.run_phase(user_input)
                st.write(response)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
                
                # Add to Ascend's memory
                st.session_state.ascend_instance.memory.chat_memory.add_ai_message(response)
                
            except Exception as e:
                error_message = f"❌ An error occurred: {e}"
                st.write(error_message)
                st.session_state.messages.append({"role": "assistant", "content": error_message})

if __name__ == "__main__":
    main()