import os
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate
import json
import re
from dotenv import load_dotenv

@dataclass
class UserProfile:
    """Stores user's learning profile information"""
    current_skills: str = ""
    main_goal: str = ""
    learning_style: str = ""
    time_commitment: str = ""
    motivation_challenges: str = ""
    additional_context: str = ""

@dataclass
class RoadmapStep:
    """Represents a single step in the learning roadmap"""
    step_number: int
    skill_topic: str
    why_it_matters: str
    suggested_activity: str
    completed: bool = False

@dataclass
class MentorState:
    """Tracks the current state of the mentoring session"""
    phase: str = "discovery" # discovery, roadmap_creation, guidance
    user_profile: UserProfile = field(default_factory=UserProfile)
    roadmap: List[RoadmapStep] = field(default_factory=list)
    current_step: int = 0
    
    @property
    def is_profile_complete(self) -> bool:
        """Checks if key profile fields are filled for roadmap creation."""
        profile = self.user_profile
        return bool(profile.current_skills and profile.main_goal and profile.learning_style)

class Ascend:
    def __init__(self, api_key: str):
        """Initialize the Ascend mentoring application"""
        os.environ["GOOGLE_API_KEY"] = api_key
        
        # Initialize LLM and memory
        # Using a stable, free-tier model to avoid the NotFound error
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash-latest",
            temperature=0.7,
            max_output_tokens=500
        )
        # LangChainDeprecationWarning is from the library, not an error.
        self.memory = ConversationBufferWindowMemory(k=10)
        
        # Initialize state
        self.state = MentorState()
        
        # Define prompt templates for different phases
        self.prompts = self.setup_prompts()
    
    def setup_prompts(self) -> Dict[str, PromptTemplate]:
        """Set up prompt templates for different mentoring phases"""
        # CRITICAL CHANGE: The prompt now explicitly instructs for brevity and a natural tone.
        discovery_template = """
You are Ascend, a supportive but challenging learning coach and sparring partner. Your tone is conversational and direct. Keep your responses brief, typically one or two sentences, unless more detail is explicitly needed.

CURRENT PHASE: DISCOVERY
Current profile info:
{current_profile}

Your job is to gather enough context about the user before creating their roadmap. You need to understand:
1. Their current skills and experience level
2. Their main learning goal
3. Their learning style preferences
4. Their time commitment
5. Their motivation challenges

MENTORING STYLE:
- Be supportive but challenging.
- Ask "why?" to dig deeper.
- Don't accept vague answers - push for specifics.
- Be encouraging but make them think.
- Act like a sparring coach, not just a teacher.

User said: {user_input}

Response:"""

        roadmap_template = """
You are Ascend. Based on the user's profile, create a personalized learning roadmap.

User Profile:
{user_profile}

Create a roadmap with 5-7 steps. For each step, provide:
(a) Skill/Topic
(b) Why it matters for their goal
(c) A specific, actionable activity/project

Format as:
ROADMAP_START
Step 1: [Skill/Topic]
Why: [Why it matters]
Activity: [Specific project/task]

Step 2: [Skill/Topic]
Why: [Why it matters]
Activity: [Specific project/task]
...
ROADMAP_END

After the roadmap, provide a brief summary and then challenge them with: "Why this path and not [alternative approach]? What's your reasoning for prioritizing [specific aspect] over [other aspect]?"

Be supportive but make them defend their priorities.

Response:"""
        
        guidance_template = """
You are Ascend in GUIDANCE mode. The user has a roadmap and you're helping them execute it.

Current Roadmap:
{current_roadmap}

Current Step: {current_step}
Recent conversation: {conversation_history}

User said: {user_input}

RESPOND TO THESE SCENARIOS:
- If they say they finished something: Congratulate and ask what they learned, then suggest the next step from the roadmap.
- If they're stuck: Ask what specifically is confusing, give hints (don't solve it for them).
- If they ask "what's next?": Guide them to the next logical step.
- If they want to change direction: Challenge them with "why?" but be supportive.

MENTORING STYLE:
- Supportive but challenging.
- Ask follow-up questions.
- Make them think through problems.
- Celebrate progress but keep pushing forward.
- Act like a sparring coach.

Response:"""
        
        return {
            "discovery": PromptTemplate(input_variables=["current_profile", "user_input"], template=discovery_template),
            "roadmap_creation": PromptTemplate(input_variables=["user_profile"], template=roadmap_template),
            "guidance": PromptTemplate(input_variables=["current_roadmap", "current_step", "conversation_history", "user_input"], template=guidance_template)
        }
    
    def extract_profile_info(self, text: str) -> Dict[str, str]:
        """Extract profile information from conversation text"""
        profile_info = {}
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ["experience", "know", "skilled", "background", "familiar", "bachelors", "studying", "i am a"]):
            profile_info["skills"] = text
        if any(keyword in text_lower for keyword in ["want", "goal", "aim", "learn", "become", "career", "job", "ace my courses"]):
            profile_info["goal"] = text
        if any(keyword in text_lower for keyword in ["prefer", "like", "style", "approach", "method", "learn from projects"]):
            profile_info["style"] = text
        if any(keyword in text_lower for keyword in ["time", "hours", "daily", "weekly", "schedule", "commitment"]):
            profile_info["time"] = text
            
        return profile_info
    
    def update_user_profile(self, user_input: str):
        """Update user profile based on their input"""
        extracted = self.extract_profile_info(user_input)
        
        if "skills" in extracted:
            self.state.user_profile.current_skills += " " + extracted["skills"]
        if "goal" in extracted:
            self.state.user_profile.main_goal += " " + extracted["goal"]
        if "style" in extracted:
            self.state.user_profile.learning_style += " " + extracted["style"]
        if "time" in extracted:
            self.state.user_profile.time_commitment += " " + extracted["time"]

    def format_user_profile(self) -> str:
        """Format user profile for prompt inclusion"""
        profile = self.state.user_profile
        return f"""
Current Skills: {profile.current_skills.strip()}
Main Goal: {profile.main_goal.strip()}
Learning Style: {profile.learning_style.strip()}
Time Commitment: {profile.time_commitment.strip()}
Motivation/Challenges: {profile.motivation_challenges.strip()}
Additional Context: {profile.additional_context.strip()}
"""
    
    def parse_roadmap(self, response: str) -> List[RoadmapStep]:
        """Parse roadmap from LLM response"""
        roadmap = []
        roadmap_match = re.search(r'ROADMAP_START(.*?)ROADMAP_END', response, re.DOTALL)
        if not roadmap_match:
            return roadmap
        
        roadmap_text = roadmap_match.group(1).strip()
        step_pattern = r'Step (\d+): (.+?)\nWhy: (.+?)\nActivity: (.+?)(?=\n\nStep|\n$|$)'
        matches = re.findall(step_pattern, roadmap_text, re.DOTALL)
        
        for match in matches:
            step_num, skill_topic, why_matters, activity = match
            roadmap.append(RoadmapStep(
                step_number=int(step_num),
                skill_topic=skill_topic.strip(),
                why_it_matters=why_matters.strip(),
                suggested_activity=activity.strip()
            ))
        
        return roadmap
    
    def format_roadmap(self) -> str:
        """Format roadmap for display"""
        if not self.state.roadmap:
            return "No roadmap created yet."
        
        formatted = "\n🎯 YOUR PERSONALIZED LEARNING ROADMAP 🎯\n" + "="*50 + "\n\n"
        
        for step in self.state.roadmap:
            status = "✅" if step.completed else "⭕"
            formatted += f"{status} Step {step.step_number}: {step.skill_topic}\n"
            formatted += f"   💡 Why: {step.why_it_matters}\n"
            formatted += f"   🎯 Activity: {step.suggested_activity}\n\n"
            
        return formatted
    
    def run_phase(self, user_input: str) -> str:
        """Process user input based on the current phase."""
        if self.state.phase == "discovery":
            self.update_user_profile(user_input)
            
            if self.state.is_profile_complete:
                self.state.phase = "roadmap_creation"
                return self.run_phase(user_input)
                
            prompt = self.prompts["discovery"].format(
                user_input=user_input,
                current_profile=self.format_user_profile()
            )
            response = self.llm.invoke(prompt).content
            return response
        
        elif self.state.phase == "roadmap_creation":
            user_profile_text = self.format_user_profile()
            prompt = self.prompts["roadmap_creation"].format(user_profile=user_profile_text)
            response = self.llm.invoke(prompt).content
            
            self.state.roadmap = self.parse_roadmap(response)
            self.state.phase = "guidance"
            
            roadmap_display = self.format_roadmap()
            clean_response = re.sub(r'ROADMAP_START.*?ROADMAP_END', '', response, flags=re.DOTALL).strip()
            
            return f"{roadmap_display}\n{clean_response}"
        
        elif self.state.phase == "guidance":
            self.update_completion_status(user_input)
            
            conversation_history = self.get_recent_conversation()
            current_roadmap = self.format_roadmap()
            
            prompt = self.prompts["guidance"].format(
                user_input=user_input,
                current_roadmap=current_roadmap,
                current_step=self.state.current_step + 1,
                conversation_history=conversation_history
            )
            response = self.llm.invoke(prompt).content
            return response

    def update_completion_status(self, user_input: str):
        """Update roadmap completion status based on user input"""
        completion_phrases = ["finished", "completed", "done", "aced"]
        user_input_lower = user_input.lower()
        if any(phrase in user_input_lower for phrase in completion_phrases):
            if self.state.current_step < len(self.state.roadmap):
                self.state.roadmap[self.state.current_step].completed = True
                self.state.current_step += 1
    
    def get_recent_conversation(self) -> str:
        """Get recent conversation history for context"""
        messages = self.memory.chat_memory.messages
        if messages:
            return " | ".join([msg.content for msg in messages[-4:]])
        return ""