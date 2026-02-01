#!/usr/bin/env python3
"""
Simple Agent Example with Opik Tracing

A minimal example that works without function calling,
demonstrating the core ADK + Opik integration.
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

# Import Google GenAI
from google import genai
from google.genai import types as genai_types

# Create client
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


@track(name="simple_chat")
async def chat_with_model(prompt: str) -> str:
    """
    Simple chat with Gemini model, traced by Opik.
    """
    response = await client.aio.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
        config=genai_types.GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=1024,
        ),
    )
    return response.text


@track(name="research_workflow")
async def research_workflow(topic: str) -> dict:
    """
    Multi-step research workflow with Opik tracing.
    Each step is traced as a nested span.
    """
    results = {}
    
    # Step 1: Generate research questions
    print("\n📝 Step 1: Generating research questions...")
    questions_prompt = f"""You are a research assistant. Generate 3 focused research questions 
    about the following topic: {topic}
    
    Format your response as a numbered list."""
    
    results["questions"] = await chat_with_model(questions_prompt)
    print(results["questions"][:200] + "...")
    
    # Step 2: Create an outline
    print("\n📋 Step 2: Creating research outline...")
    outline_prompt = f"""Based on these research questions about {topic}:
    {results["questions"]}
    
    Create a brief outline for a research report. Include 3-4 main sections."""
    
    results["outline"] = await chat_with_model(outline_prompt)
    print(results["outline"][:200] + "...")
    
    # Step 3: Write a summary
    print("\n✍️ Step 3: Writing executive summary...")
    summary_prompt = f"""Based on your research about {topic}, write a brief executive summary 
    (2-3 paragraphs) covering the key points and insights."""
    
    results["summary"] = await chat_with_model(summary_prompt)
    print(results["summary"][:300] + "...")
    
    return results


async def main():
    """Run the simple agent demo."""
    print("\n" + "=" * 60)
    print("🔬 Simple Agent Demo with Opik Tracing")
    print("=" * 60)
    
    # Example 1: Simple chat
    print("\n--- Example 1: Simple Chat ---")
    response = await chat_with_model("What are the top 3 benefits of AI agents?")
    print(f"\n🤖 Response:\n{response}")
    
    # Example 2: Multi-step workflow
    print("\n--- Example 2: Research Workflow ---")
    topic = "Large Language Model agents and their applications"
    results = await research_workflow(topic)
    
    print("\n" + "=" * 60)
    print("✅ Demo Complete!")
    print("=" * 60)
    print("\n📊 Check your Opik dashboard to see the traced spans!")
    print("   - simple_chat traces")
    print("   - research_workflow with nested spans")
    print("\n🔗 View traces at: https://www.comet.com/opik")


if __name__ == "__main__":
    asyncio.run(main())
