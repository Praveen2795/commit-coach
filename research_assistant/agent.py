"""
Main agent definition for the Research Assistant.

This module defines the root agent that coordinates all sub-agents.
"""

from google.adk.agents import Agent, LlmAgent, SequentialAgent
from google.adk.tools.agent_tool import AgentTool
from google.genai import types

from .config import config
from .prompts import ROOT_AGENT_INSTRUCTION
from .sub_agents import (
    research_agent,
    analyst_agent,
    writer_agent,
    fact_checker_agent,
)

MODEL = config.model_name


# =============================================================================
# CONTENT PIPELINE (Sequential Agent)
# =============================================================================

content_pipeline = SequentialAgent(
    name="content_pipeline",
    description=(
        "A sequential pipeline that creates verified content: "
        "Research → Analysis → Writing → Fact-Checking. "
        "Use this for comprehensive content creation with verification."
    ),
    sub_agents=[
        research_agent,
        analyst_agent,
        writer_agent,
        fact_checker_agent,
    ],
)


# =============================================================================
# ROOT AGENT (Coordinator)
# =============================================================================

root_agent = LlmAgent(
    name="research_coordinator",
    model=MODEL,
    description=(
        "The main coordinator agent that orchestrates research and content "
        "creation tasks using specialized sub-agents."
    ),
    instruction=ROOT_AGENT_INSTRUCTION,
    generate_content_config=types.GenerateContentConfig(
        temperature=0.7,
    ),
    # Using AgentTool allows the coordinator to delegate to sub-agents
    tools=[
        AgentTool(agent=research_agent),
        AgentTool(agent=analyst_agent),
        AgentTool(agent=writer_agent),
        AgentTool(agent=fact_checker_agent),
        AgentTool(agent=content_pipeline),
    ],
)
