#!/usr/bin/env python3
"""
Google ADK + Opik with Token & Cost Tracking

Uses LiteLLM wrapper to enable automatic token counting and cost tracking.
Based on: https://www.comet.com/docs/opik/integrations/adk
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Verify API key
if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Please set GOOGLE_API_KEY in your .env file")
    sys.exit(1)

# Set GEMINI_API_KEY for LiteLLM (it uses this env var)
os.environ["GEMINI_API_KEY"] = os.getenv("GOOGLE_API_KEY")

# Import Opik
import opik
from opik.integrations.adk import OpikTracer, track_adk_agent_recursive

# Configure Opik
opik.configure(
    api_key=os.getenv("OPIK_API_KEY"),
    workspace=os.getenv("OPIK_WORKSPACE"),
)
print("✅ Opik configured")

# Import Google ADK with LiteLLM
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

# 🔑 Use LiteLLM wrapper for token/cost tracking!
llm = LiteLlm(model="gemini/gemini-2.0-flash")

# Create the ADK agent with LiteLLM model
research_agent = LlmAgent(
    name="research_assistant",
    model=llm,  # Using LiteLLM instead of string
    description="A helpful research assistant that answers questions about AI and technology.",
    instruction="""You are a knowledgeable research assistant specializing in AI and technology.
    
    Your responsibilities:
    - Answer questions clearly and accurately
    - Provide structured, well-organized responses
    - Include relevant examples when helpful
    - Be helpful, accurate, and concise.""",
)

# Configure Opik tracer with metadata
opik_tracer = OpikTracer(
    name="research-assistant-litellm",
    tags=["adk", "litellm", "gemini", "cost-tracking"],
    metadata={
        "environment": "development",
        "model": "gemini/gemini-2.0-flash",
        "framework": "google-adk",
        "wrapper": "litellm",
    },
    project_name="research-assistant-adk"
)

# Instrument the agent
track_adk_agent_recursive(research_agent, opik_tracer)
print("✅ Agent instrumented with OpikTracer + LiteLLM")


async def run_query(query: str) -> str:
    """Run a single query through the instrumented agent."""
    session_service = InMemorySessionService()
    
    runner = Runner(
        agent=research_agent,
        app_name="research-assistant-adk",
        session_service=session_service,
    )
    
    session = await session_service.create_session(
        app_name="research-assistant-adk",
        user_id="demo-user",
    )
    
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=query)]
    )
    
    full_response = ""
    
    # Process ALL events (don't break early - important for complete traces!)
    async for event in runner.run_async(
        user_id="demo-user",
        session_id=session.id,
        new_message=user_content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, 'text') and part.text:
                    full_response += part.text
    
    return full_response


async def main():
    """Run the demo with cost tracking."""
    print("\n" + "=" * 60)
    print("🤖 Google ADK + Opik with Token & Cost Tracking")
    print("=" * 60)
    
    queries = [
        "What are AI agents? Answer in 2-3 sentences.",
        "Name 3 benefits of multi-agent systems briefly.",
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n--- Query {i} ---")
        print(f"📝 {query}")
        print("-" * 40)
        
        response = await run_query(query)
        
        print(f"\n🤖 Response:\n{response}")
        print("=" * 60)
    
    # Flush to ensure all traces are sent
    opik_tracer.flush()
    
    print("\n✅ Demo Complete!")
    print("\n📊 Check your Opik dashboard for:")
    print("   ✓ Token usage (input/output tokens)")
    print("   ✓ Cost estimates")
    print("   ✓ Detailed span hierarchy")
    print("\n🔗 View traces at: https://www.comet.com/opik")


if __name__ == "__main__":
    asyncio.run(main())
