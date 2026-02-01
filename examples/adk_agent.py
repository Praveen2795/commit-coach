#!/usr/bin/env python3
"""
Google ADK Agent Example with Opik Tracing

This example demonstrates how to use Google ADK's LlmAgent
with Opik tracing for observability.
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

# Import Opik for tracing
import opik
from opik import track

# Configure Opik
opik.configure(
    api_key=os.getenv("OPIK_API_KEY"),
    workspace=os.getenv("OPIK_WORKSPACE"),
)
print("✅ Opik configured for tracing")

# Import Google ADK
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

# Create a simple research assistant agent (no tools)
research_agent = LlmAgent(
    name="research_assistant",
    model="gemini-2.0-flash",
    description="A helpful research assistant that answers questions about AI and technology.",
    instruction="""You are a knowledgeable research assistant specializing in AI and technology.
    
    Your responsibilities:
    - Answer questions clearly and accurately
    - Provide structured, well-organized responses
    - Include relevant examples when helpful
    - Cite key concepts and developments
    
    Always be helpful, accurate, and concise.""",
)


@track(name="adk_agent_session")
async def run_agent_session(query: str) -> str:
    """
    Run a single query through the ADK agent with Opik tracing.
    """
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
    """Run the ADK agent demo."""
    print("\n" + "=" * 60)
    print("🤖 Google ADK Agent with Opik Tracing")
    print("=" * 60)
    
    queries = [
        "What are AI agents and how do they differ from traditional chatbots?",
        "Explain the concept of multi-agent systems in 3 bullet points.",
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n--- Query {i} ---")
        print(f"📝 {query}")
        print("-" * 40)
        
        response = await run_agent_session(query)
        
        print(f"\n🤖 Response:\n{response}")
        print("=" * 60)
    
    print("\n✅ Demo Complete!")
    print("\n📊 Check your Opik dashboard to see the traced agent sessions!")
    print("🔗 View traces at: https://www.comet.com/opik")


if __name__ == "__main__":
    asyncio.run(main())
