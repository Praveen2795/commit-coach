"""
CommitCoach Agents

Multi-agent system using Google ADK with Opik tracing.
"""

import json
import os
import uuid
from datetime import date, datetime
from typing import Optional

from dotenv import load_dotenv

# Load environment
load_dotenv()

# Google ADK imports
from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.models import Gemini

# Opik imports
import opik
from opik.integrations.adk import OpikTracer, track_adk_agent_recursive

# Local imports
from .config import config
from .prompts import (
    INTAKE_AGENT_INSTRUCTION,
    PLAN_AGENT_INSTRUCTION,
    SCHEDULER_AGENT_INSTRUCTION,
    CRITIC_AGENT_INSTRUCTION,
    COACH_AGENT_INSTRUCTION,
    ORCHESTRATOR_SYSTEM_PROMPT,
)
from .tools import (
    save_plan,
    get_plan,
    record_check_in,
    get_progress_stats,
    allocate_schedule,
    generate_plan_id,
)


# =============================================================================
# CONFIGURE OPIK
# =============================================================================

def setup_opik():
    """Configure Opik for tracing."""
    opik.configure(
        api_key=os.getenv("OPIK_API_KEY"),
        workspace=os.getenv("OPIK_WORKSPACE"),
    )
    print("✅ Opik configured for CommitCoach")


# =============================================================================
# LLM SETUP
# =============================================================================

def get_llm():
    """Get the native Gemini model instance for proper token tracking."""
    # Use native Gemini model for proper token usage tracking with Opik
    # The model name format for native Gemini is just the model name without provider prefix
    model_name = config.model_name
    if model_name.startswith("gemini/"):
        model_name = model_name.replace("gemini/", "")
    return Gemini(model=model_name)


# =============================================================================
# INDIVIDUAL AGENTS
# =============================================================================

def create_intake_agent() -> LlmAgent:
    """Create the Intake Agent for goal extraction."""
    return LlmAgent(
        name="intake_agent",
        model=get_llm(),
        description="Extracts user goals and constraints quickly with max 3 questions",
        instruction=INTAKE_AGENT_INSTRUCTION,
        output_key="goal_intake",
    )


def create_plan_agent() -> LlmAgent:
    """Create the Plan Agent for task decomposition."""
    return LlmAgent(
        name="plan_agent",
        model=get_llm(),
        description="Creates milestones and actionable tasks from goals",
        instruction=PLAN_AGENT_INSTRUCTION,
        output_key="plan_draft",
    )


def create_scheduler_agent() -> LlmAgent:
    """Create the Scheduler Agent for time allocation."""
    return LlmAgent(
        name="scheduler_agent",
        model=get_llm(),
        description="Allocates tasks to a 7-day schedule respecting constraints",
        instruction=SCHEDULER_AGENT_INSTRUCTION,
        output_key="schedule",
    )


def create_critic_agent() -> LlmAgent:
    """Create the Critic Agent for plan review."""
    return LlmAgent(
        name="critic_agent",
        model=get_llm(),
        description="Reviews plans for feasibility and quality",
        instruction=CRITIC_AGENT_INSTRUCTION,
        output_key="critic_feedback",
    )


def create_coach_agent() -> LlmAgent:
    """Create the Coach Agent for presentation and check-ins."""
    return LlmAgent(
        name="coach_agent",
        model=get_llm(),
        description="Presents plans and handles daily check-ins with recovery support",
        instruction=COACH_AGENT_INSTRUCTION,
        output_key="coach_response",
    )


# =============================================================================
# ORCHESTRATED PIPELINES
# =============================================================================

def create_planning_pipeline() -> SequentialAgent:
    """
    Create the full planning pipeline.
    
    Flow: Intake → Plan → Schedule → Critique → Coach
    """
    return SequentialAgent(
        name="planning_pipeline",
        description="Complete planning pipeline from goal to 7-day plan",
        sub_agents=[
            create_intake_agent(),
            create_plan_agent(),
            create_scheduler_agent(),
            create_critic_agent(),
            create_coach_agent(),
        ],
    )


def create_checkin_agent() -> LlmAgent:
    """Create a standalone check-in agent for daily use."""
    return LlmAgent(
        name="checkin_agent",
        model=get_llm(),
        description="Handles daily check-ins and plan adjustments",
        instruction=f"""{COACH_AGENT_INSTRUCTION}

## ADDITIONAL CHECK-IN CONTEXT
You are now handling a daily check-in. The user will tell you:
- Whether they completed today's tasks (done/partial/missed)
- Any challenges they faced

Your job:
1. Acknowledge their effort (no guilt for misses!)
2. Update their streak and progress
3. Adjust tomorrow's plan if needed
4. Provide the MVD option if they're struggling
5. Give a brief, genuine motivational message

Remember: Recovery > Perfection. A missed day is data, not failure.""",
        output_key="checkin_response",
    )


# =============================================================================
# MAIN COMMITCOACH AGENT
# =============================================================================

def create_commitcoach_agent() -> LlmAgent:
    """
    Create the main CommitCoach coordinator agent.
    
    This single agent handles:
    - Initial goal intake (max 3 questions)
    - Plan creation with defaults
    - Daily check-ins
    - Recovery when days are missed
    """
    return LlmAgent(
        name="commitcoach",
        model=get_llm(),
        description="CommitCoach - Your anti-rabbit-hole goal execution partner",
        instruction=f"""{ORCHESTRATOR_SYSTEM_PROMPT}

## YOUR COMPLETE WORKFLOW

### PHASE 1: GOAL INTAKE (Max 3 questions)
When user shares a goal:
1. Acknowledge the goal
2. Ask AT MOST 3 clarifying questions about:
   - Time available per day (default: 30 min)
   - Days per week (default: weekdays)
   - Any deadline (default: ongoing)
3. If they don't answer, USE DEFAULTS and proceed

### PHASE 2: PLAN CREATION
Create a complete 7-day plan with:
1. Clear milestones (2-3 for the week)
2. Daily tasks with:
   - Action verbs (Write, Read, Practice, etc.)
   - Time estimates
   - Clear "done" criteria
3. Success metric for the week
4. MVD (Minimum Viable Day) - what to do if struggling
5. Recovery rule - how to get back on track

### PHASE 3: CHECK-INS
When user checks in:
- ✅ Done: Celebrate briefly, preview tomorrow
- ⚠️ Partial: Acknowledge effort, adjust if needed
- ❌ Missed: No guilt! Provide MVD and recovery path

### OUTPUT FORMAT FOR PLANS
Present plans in this structure:

📋 **Your 7-Day Plan: [Goal Summary]**

🎯 **Success Metric:** [Measurable outcome]

**Week Overview:**
- Day 1 (Mon): [Tasks] - [X min]
- Day 2 (Tue): [Tasks] - [X min]
... etc.

🔥 **Milestones:**
1. [Day X] - [Milestone 1]
2. [Day X] - [Milestone 2]

🛟 **If You Miss a Day (MVD):**
[Simple 15-min task to maintain momentum]

🔄 **Recovery Rule:**
[How to get back on track]

---
Ready to start? Your first task is: [Day 1 Task]
""",
    )


# =============================================================================
# OPIK-INSTRUMENTED AGENTS
# =============================================================================

def create_traced_commitcoach(project_name: Optional[str] = None):
    """
    Create CommitCoach with full Opik tracing.
    
    Returns tuple of (agent, tracer) for use with ADK Runner.
    """
    setup_opik()
    
    # Suppress LiteLLM Gemini warning
    os.environ["ADK_SUPPRESS_GEMINI_LITELLM_WARNINGS"] = "true"
    
    # Create the agent
    agent = create_commitcoach_agent()
    
    # Create Opik tracer with rich metadata
    tracer = OpikTracer(
        name="commitcoach-main",
        tags=["commitcoach", "goal-planning", "multi-agent"],
        metadata={
            "environment": os.getenv("ENVIRONMENT", "development"),
            "model": config.model_name,
            "framework": "google-adk",
            "max_questions": config.max_clarifying_questions,
            "plan_duration_days": config.plan_duration_days,
        },
        project_name=project_name or config.opik_project_name,
    )
    
    # Instrument the agent
    track_adk_agent_recursive(agent, tracer)
    print("✅ CommitCoach agent instrumented with Opik tracing")
    
    return agent, tracer


def create_traced_planning_pipeline(project_name: Optional[str] = None):
    """
    Create the full planning pipeline with Opik tracing.
    
    This traces each sub-agent individually for detailed visibility.
    """
    setup_opik()
    
    # Create the pipeline
    pipeline = create_planning_pipeline()
    
    # Create Opik tracer
    tracer = OpikTracer(
        name="commitcoach-pipeline",
        tags=["commitcoach", "pipeline", "multi-agent"],
        metadata={
            "environment": os.getenv("ENVIRONMENT", "development"),
            "model": config.model_name,
            "framework": "google-adk",
            "pipeline_stages": ["intake", "plan", "schedule", "critique", "coach"],
        },
        project_name=project_name or config.opik_project_name,
    )
    
    # Instrument all agents
    track_adk_agent_recursive(pipeline, tracer)
    print("✅ CommitCoach pipeline instrumented with Opik tracing")
    
    return pipeline, tracer
