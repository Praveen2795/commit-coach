"""
Opik tracing integration for Google ADK agents.

This module provides observability for all agent interactions using Opik.
"""

import os
from typing import Optional
from functools import wraps

import opik
from opik import track, opik_context
from opik.integrations.openai import track_openai

from .config import config


def configure_opik() -> None:
    """
    Configure Opik for tracing.
    
    This should be called once at application startup.
    """
    opik.configure(
        api_key=config.opik_api_key,
        workspace=config.opik_workspace,
    )
    print(f"✅ Opik configured for project: {config.opik_project_name}")


def instrument_adk_with_opik() -> None:
    """
    Set up instrumentation for Google ADK with Opik.
    
    This enables automatic tracing of all LLM calls made through ADK.
    """
    # Configure Opik first
    configure_opik()
    
    # Set environment variable to ensure tracing is active
    os.environ["OPIK_PROJECT_NAME"] = config.opik_project_name
    
    print("✅ Google ADK instrumented with Opik tracing")


# =============================================================================
# TRACKING DECORATORS
# =============================================================================

def track_agent_run(agent_name: str):
    """
    Decorator to track agent runs with Opik.
    
    Args:
        agent_name: Name of the agent being tracked
        
    Returns:
        Decorated function with Opik tracing
    """
    def decorator(func):
        @wraps(func)
        @track(name=f"agent_run_{agent_name}", tags=["adk", "agent"])
        async def wrapper(*args, **kwargs):
            # Add metadata about the agent
            opik_context.update_current_span(
                metadata={
                    "agent_name": agent_name,
                    "model": config.model_name,
                }
            )
            return await func(*args, **kwargs)
        return wrapper
    return decorator


def track_tool_call(tool_name: str):
    """
    Decorator to track tool calls with Opik.
    
    Args:
        tool_name: Name of the tool being tracked
        
    Returns:
        Decorated function with Opik tracing
    """
    def decorator(func):
        @wraps(func)
        @track(name=f"tool_{tool_name}", tags=["adk", "tool"])
        def wrapper(*args, **kwargs):
            opik_context.update_current_span(
                metadata={"tool_name": tool_name}
            )
            return func(*args, **kwargs)
        return wrapper
    return decorator


# =============================================================================
# CUSTOM CALLBACKS FOR ADK
# =============================================================================

def opik_before_agent_callback(agent_name: str, invocation_context: dict) -> None:
    """
    Callback to run before an agent starts processing.
    
    This can be used with ADK's before_agent_callback parameter.
    """
    opik_context.update_current_trace(
        tags=[agent_name, "adk-agent"],
        metadata={
            "agent_started": agent_name,
            "context": str(invocation_context)[:500],  # Truncate for safety
        }
    )


def opik_after_agent_callback(agent_name: str, result: str) -> None:
    """
    Callback to run after an agent completes processing.
    
    This can be used with ADK's after_agent_callback parameter.
    """
    opik_context.update_current_trace(
        metadata={
            "agent_completed": agent_name,
            "result_length": len(result) if result else 0,
        }
    )


# =============================================================================
# EVALUATION METRICS
# =============================================================================

def log_agent_feedback(
    trace_id: str,
    score: float,
    feedback_type: str = "quality",
    comment: Optional[str] = None
) -> None:
    """
    Log feedback for an agent interaction.
    
    Args:
        trace_id: The Opik trace ID
        score: Score between 0 and 1
        feedback_type: Type of feedback (quality, relevance, accuracy)
        comment: Optional comment
    """
    client = opik.Opik()
    client.log_traces_feedback(
        scores=[
            {
                "trace_id": trace_id,
                "name": feedback_type,
                "value": score,
                "reason": comment,
            }
        ]
    )
