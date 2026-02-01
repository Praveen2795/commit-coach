#!/usr/bin/env python3
"""
CommitCoach Demo - Plan Creation

Demonstrates the core CommitCoach functionality:
- Goal intake with max 3 questions
- 7-day plan generation
- Opik tracing for observability
"""

import asyncio
import os
import sys

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Verify API keys
if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Please set GOOGLE_API_KEY in your .env file")
    sys.exit(1)

# Import CommitCoach
from commitcoach.agents import create_traced_commitcoach
from commitcoach.evaluations import evaluate_response

# Google ADK
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types


async def create_plan(goal: str) -> str:
    """
    Create a 7-day plan for a goal using CommitCoach.
    """
    # Create traced agent
    agent, tracer = create_traced_commitcoach()
    
    # Set up runner
    session_service = InMemorySessionService()
    runner = Runner(
        agent=agent,
        app_name="commitcoach",
        session_service=session_service,
    )
    
    # Create session
    session = await session_service.create_session(
        app_name="commitcoach",
        user_id="demo-user",
    )
    
    # Create message
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=goal)]
    )
    
    # Run agent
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
    
    # Flush traces
    tracer.flush()
    
    return full_response


async def main():
    """Run the CommitCoach demo."""
    print("\n" + "=" * 70)
    print("🎯 CommitCoach: The Anti-Rabbit-Hole Goal Coach")
    print("=" * 70)
    
    # Demo goals
    demo_goals = [
        # Clear goal with constraints
        "I want to publish 1 technical blog post per week. I have 45 minutes on weekdays.",
        
        # Vague goal (should use defaults)
        # "I want to get better at coding",
    ]
    
    for goal in demo_goals:
        print(f"\n📝 USER GOAL: {goal}")
        print("-" * 70)
        
        response = await create_plan(goal)
        
        print(f"\n🤖 COMMITCOACH RESPONSE:\n{response}")
        print("-" * 70)
        
        # Evaluate the response
        print("\n📊 EVALUATION SCORES:")
        eval_results = evaluate_response(response, minutes_per_day=45)
        
        for metric, data in eval_results.items():
            if metric != "overall_score":
                score = data["score"]
                reason = data["reason"]
                emoji = "✅" if score >= 0.7 else "⚠️" if score >= 0.4 else "❌"
                print(f"  {emoji} {metric}: {score:.2f} - {reason}")
        
        print(f"\n  📈 Overall Score: {eval_results['overall_score']:.2f}")
        print("=" * 70)
    
    print("\n✅ Demo Complete!")
    print("\n📊 Check your Opik dashboard at: https://www.comet.com/opik")
    print("   Project: commitcoach")


if __name__ == "__main__":
    asyncio.run(main())
