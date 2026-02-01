"""Sub-agents for the Research Assistant system."""

from google.adk.agents import Agent, LlmAgent
from google.adk.tools import google_search, FunctionTool

from .config import config
from .prompts import (
    RESEARCH_AGENT_INSTRUCTION,
    ANALYST_AGENT_INSTRUCTION,
    WRITER_AGENT_INSTRUCTION,
    FACT_CHECKER_INSTRUCTION,
)
from .tools import (
    save_research_notes,
    create_outline,
    analyze_text_sentiment,
    format_as_markdown,
)

MODEL = config.model_name


# =============================================================================
# RESEARCH AGENT
# =============================================================================

research_agent = LlmAgent(
    name="research_agent",
    model=MODEL,
    description=(
        "A research specialist that searches the web and gathers information "
        "on any topic. Use this agent when you need to find facts, data, or "
        "background information."
    ),
    instruction=RESEARCH_AGENT_INSTRUCTION,
    output_key="research_findings",
    tools=[
        google_search,
        FunctionTool(save_research_notes),
    ],
)


# =============================================================================
# ANALYST AGENT
# =============================================================================

analyst_agent = LlmAgent(
    name="analyst_agent",
    model=MODEL,
    description=(
        "An analysis specialist that examines information, identifies patterns, "
        "and provides insights. Use this agent when you need to analyze data "
        "or draw conclusions from research."
    ),
    instruction=ANALYST_AGENT_INSTRUCTION,
    output_key="analysis_results",
    tools=[
        FunctionTool(analyze_text_sentiment),
    ],
)


# =============================================================================
# WRITER AGENT
# =============================================================================

writer_agent = LlmAgent(
    name="writer_agent",
    model=MODEL,
    description=(
        "A content writer that creates clear, engaging written content. "
        "Use this agent when you need to write articles, reports, summaries, "
        "or any other content."
    ),
    instruction=WRITER_AGENT_INSTRUCTION,
    output_key="written_content",
    tools=[
        FunctionTool(create_outline),
        FunctionTool(format_as_markdown),
    ],
)


# =============================================================================
# FACT CHECKER AGENT
# =============================================================================

fact_checker_agent = LlmAgent(
    name="fact_checker_agent",
    model=MODEL,
    description=(
        "A fact-checking specialist that verifies claims and ensures accuracy. "
        "Use this agent to validate information before publishing."
    ),
    instruction=FACT_CHECKER_INSTRUCTION,
    output_key="fact_check_results",
    tools=[
        google_search,
    ],
)
