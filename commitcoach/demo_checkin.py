#!/usr/bin/env python3
"""
CommitCoach Demo - Daily Check-in

Demonstrates the check-in functionality:
- Handling done/partial/missed status
- Recovery and plan adjustment
- Streak tracking
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Please set GOOGLE_API_KEY in your .env file")
    sys.exit(1)

from commitcoach.agents import create_traced_commitcoach

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types


async def simulate_checkin_conversation():
    """
    Simulate a multi-turn check-in conversation.
    """
    # Create traced agent
    agent, tracer = create_traced_commitcoach()
    
    # Set up runner with persistent session
    session_service = InMemorySessionService()
    runner = Runner(
        agent=agent,
        app_name="commitcoach",
        session_service=session_service,
    )
    
    session = await session_service.create_session(
        app_name="commitcoach",
        user_id="demo-user",
    )
    
    async def send_message(message: str) -> str:
        """Send a message and get response."""
        user_content = genai_types.Content(
            role="user",
            parts=[genai_types.Part.from_text(text=message)]
        )
        
        response = ""
        async for event in runner.run_async(
            user_id="demo-user",
            session_id=session.id,
            new_message=user_content,
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        response += part.text
        return response
    
    print("\n" + "=" * 70)
    print("🎯 CommitCoach: Daily Check-in Demo")
    print("=" * 70)
    
    # Conversation flow
    conversation = [
        # Initial goal
        ("USER", "I want to write a technical blog post this week. I have 30 minutes on weekdays."),
        
        # Day 2 check-in - Done
        ("USER", "Day 2 check-in: I completed the outline as planned! ✅"),
        
        # Day 3 check-in - Missed
        ("USER", "Day 3 check-in: I missed today completely. Work emergency came up. ❌"),
        
        # Day 4 - Partial
        ("USER", "Day 4 check-in: Only got 10 minutes done, started the introduction but didn't finish. ⚠️"),
    ]
    
    for role, message in conversation:
        print(f"\n{'👤' if role == 'USER' else '🤖'} {role}:")
        print(f"   {message}")
        
        if role == "USER":
            print("\n🤖 COMMITCOACH:")
            response = await send_message(message)
            # Print with indentation
            for line in response.split("\n"):
                print(f"   {line}")
        
        print("-" * 70)
    
    tracer.flush()
    
    print("\n✅ Check-in Demo Complete!")
    print("\n📊 View the conversation trace at: https://www.comet.com/opik")


if __name__ == "__main__":
    asyncio.run(simulate_checkin_conversation())
