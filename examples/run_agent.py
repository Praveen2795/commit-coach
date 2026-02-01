"""
Example: Running the Research Assistant with Opik tracing.

This script demonstrates how to run the multi-agent research assistant
and observe all interactions in Opik.
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Set Google API key as environment variable (required by ADK)
os.environ.setdefault("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY", ""))

# Import ADK components
from google.adk.runners import InMemoryRunner
from google.genai import types as genai_types

# Import our modules
from research_assistant.agent import root_agent
from research_assistant.tracing import instrument_adk_with_opik
from research_assistant.config import config

import opik
from opik import track


# Initialize Opik tracing
instrument_adk_with_opik()


@track(name="research_session", tags=["demo", "research-assistant"])
async def run_research_session(user_query: str) -> str:
    """
    Run a research session with the agent.
    
    Args:
        user_query: The user's research request
        
    Returns:
        The agent's response
    """
    # Create runner for in-memory execution
    runner = InMemoryRunner(
        agent=root_agent,
        app_name="research-assistant",
    )
    
    # Create a session
    session = await runner.session_service.create_session(
        app_name="research-assistant",
        user_id="demo-user",
    )
    
    print(f"\n{'='*60}")
    print(f"📝 User Query: {user_query}")
    print(f"{'='*60}\n")
    
    # Collect the response
    full_response = ""
    
    # Create a proper message content object
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=user_query)]
    )
    
    # Run the agent
    async for event in runner.run_async(
        user_id="demo-user",
        session_id=session.id,
        new_message=user_content,
    ):
        # Print events as they come
        if hasattr(event, 'content') and event.content:
            if hasattr(event.content, 'parts'):
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        print(part.text, end="", flush=True)
                        full_response += part.text
    
    print(f"\n\n{'='*60}")
    print("✅ Research session complete!")
    print(f"{'='*60}\n")
    
    return full_response


async def main():
    """Main entry point for the demo."""
    
    print("\n" + "="*60)
    print("🔬 Research Assistant with Opik Tracing")
    print("="*60 + "\n")
    
    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease set up your .env file with:")
        print("  - GOOGLE_API_KEY")
        print("  - OPIK_API_KEY")
        print("  - OPIK_WORKSPACE")
        return
    
    # Example research queries to demonstrate the system
    demo_queries = [
        "Research the latest developments in AI agents and provide a brief summary.",
    ]
    
    for query in demo_queries:
        try:
            response = await run_research_session(query)
            print(f"\n📊 View traces in Opik Dashboard:")
            print(f"   https://www.comet.com/opik/{config.opik_workspace}/{config.opik_project_name}")
        except Exception as e:
            print(f"❌ Error: {e}")
            raise
    
    # Flush traces to ensure they're sent
    opik.flush_tracker()
    print("\n✅ All traces flushed to Opik!")


if __name__ == "__main__":
    asyncio.run(main())
