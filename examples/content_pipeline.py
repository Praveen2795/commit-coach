"""
Example: Using the Sequential Pipeline for content creation.

This demonstrates the content pipeline that runs:
Research → Analysis → Writing → Fact-Checking
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Set Google API key as environment variable (required by ADK)
os.environ.setdefault("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY", ""))

from google.adk.runners import InMemoryRunner

from research_assistant.agent import content_pipeline
from research_assistant.tracing import instrument_adk_with_opik
from research_assistant.config import config

import opik
from opik import track


# Initialize Opik tracing
instrument_adk_with_opik()


@track(name="content_creation_pipeline", tags=["pipeline", "content"])
async def run_content_pipeline(topic: str) -> dict:
    """
    Run the full content creation pipeline.
    
    Args:
        topic: The topic to create content about
        
    Returns:
        Dictionary with results from each stage
    """
    runner = InMemoryRunner(
        agent=content_pipeline,
        app_name="content-pipeline",
    )
    
    session = await runner.session_service.create_session(
        app_name="content-pipeline",
        user_id="pipeline-user",
    )
    
    print(f"\n{'='*60}")
    print(f"📝 Content Pipeline Topic: {topic}")
    print(f"{'='*60}")
    print("\n🔄 Running pipeline stages:")
    print("   1. Research Agent → Gathering information")
    print("   2. Analyst Agent → Analyzing findings")
    print("   3. Writer Agent → Creating content")
    print("   4. Fact Checker → Verifying accuracy")
    print(f"{'='*60}\n")
    
    results = {
        "topic": topic,
        "stages": [],
        "final_output": "",
    }
    
    async for event in runner.run_async(
        user_id="pipeline-user",
        session_id=session.id,
        new_message=f"Create comprehensive content about: {topic}",
    ):
        if hasattr(event, 'content') and event.content:
            if hasattr(event.content, 'parts'):
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        print(part.text, end="", flush=True)
                        results["final_output"] += part.text
    
    print(f"\n\n{'='*60}")
    print("✅ Content pipeline complete!")
    print(f"{'='*60}\n")
    
    return results


async def main():
    """Main entry point."""
    
    print("\n" + "="*60)
    print("🏭 Content Creation Pipeline with Opik Tracing")
    print("="*60 + "\n")
    
    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        return
    
    # Example topics
    topics = [
        "The impact of large language models on software development in 2025",
    ]
    
    for topic in topics:
        try:
            results = await run_content_pipeline(topic)
            
            print(f"\n📊 Pipeline Results:")
            print(f"   Topic: {results['topic']}")
            print(f"   Output Length: {len(results['final_output'])} characters")
            print(f"\n   View traces: https://www.comet.com/opik")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            raise
    
    # Flush traces
    opik.flush_tracker()
    print("\n✅ All traces flushed to Opik!")


if __name__ == "__main__":
    asyncio.run(main())
