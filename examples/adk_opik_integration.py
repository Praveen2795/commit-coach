#!/usr/bin/env python3
"""
Google ADK + Opik Official Integration

This example uses the official Opik ADK integration with:
- OpikTracer for automatic callback instrumentation
- track_adk_agent_recursive for one-line setup
- Automatic cost tracking and agent graph visualization

Based on: https://www.comet.com/docs/opik/integrations/adk
"""

import asyncio
import os
import sys

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Verify API key is set
if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Please set GOOGLE_API_KEY in your .env file")
    sys.exit(1)

# Import Opik
import opik
from opik.integrations.adk import OpikTracer, track_adk_agent_recursive

# Configure Opik
opik.configure(
    api_key=os.getenv("OPIK_API_KEY"),
    workspace=os.getenv("OPIK_WORKSPACE"),
)
print("✅ Opik configured")

# Import Google ADK
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types


# Create the ADK agent
research_agent = LlmAgent(
    name="research_assistant",
    model="gemini-2.0-flash",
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
    name="research-assistant",
    tags=["adk", "research", "gemini"],
    metadata={
        "environment": "development",
        "model": "gemini-2.0-flash",
        "framework": "google-adk",
    },
    project_name="research-assistant-adk"
)

# 🔑 KEY: One-line instrumentation for the entire agent hierarchy!
track_adk_agent_recursive(research_agent, opik_tracer)
print("✅ Agent instrumented with OpikTracer")


async def run_query(query: str) -> str:
    """Run a single query through the instrumented agent."""
    # Create session service
    session_service = InMemorySessionService()
    
    # Create runner
    runner = Runner(
        agent=research_agent,
        app_name="research-assistant-adk",
        session_service=session_service,
    )
    
    # Create session
    session = await session_service.create_session(
        app_name="research-assistant-adk",
        user_id="demo-user",
    )
    
    # Create proper message content
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=query)]
    )
    
    # Run the agent and collect response
    full_response = ""
    
    # IMPORTANT: Process ALL events, don't break early!
    # This ensures OpikTracer captures the complete trace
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
    """Run the demo."""
    print("\n" + "=" * 60)
    print("🤖 Google ADK + Opik Official Integration Demo")
    print("=" * 60)
    
    queries = [
        "What is the difference between AI agents and chatbots?",
        "List 3 key benefits of multi-agent systems.",
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n--- Query {i} ---")
        print(f"📝 {query}")
        print("-" * 40)
        
        response = await run_query(query)
        
        print(f"\n🤖 Response:\n{response}")
        print("=" * 60)
    
    # Flush traces to ensure all data is sent
    opik_tracer.flush()
    
    print("\n✅ Demo Complete!")
    print("\n📊 Check your Opik dashboard for:")
    print("   - Detailed trace hierarchy")
    print("   - Token usage & cost tracking")
    print("   - Agent graph visualization")
    print("\n🔗 View traces at: https://www.comet.com/opik")


if __name__ == "__main__":
    asyncio.run(main())
