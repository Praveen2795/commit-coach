#!/usr/bin/env python3
"""
CommitCoach Evaluation Runner

Runs CommitCoach against the test dataset and logs results to Opik.
"""

import asyncio
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    print("❌ Please set GOOGLE_API_KEY in your .env file")
    sys.exit(1)

import opik
from opik import track
from opik.evaluation import evaluate
from opik.evaluation.metrics import Equals, Contains

from commitcoach.agents import create_traced_commitcoach
from commitcoach.dataset import get_test_goals, get_demo_goals, GOALS_BY_CATEGORY
from commitcoach.evaluations import (
    get_all_metrics,
    evaluate_response,
    RabbitHoleScore,
    FeasibilityScore,
    ActionabilityScore,
    PlanCompletenessScore,
    RecoveryQualityScore,
)

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types


# Global agent and runner (reused across evaluations)
_agent = None
_tracer = None
_runner = None
_session_service = None


def setup_agent():
    """Initialize the agent once for all evaluations."""
    global _agent, _tracer, _runner, _session_service
    
    _agent, _tracer = create_traced_commitcoach(project_name="commitcoach-eval")
    _session_service = InMemorySessionService()
    _runner = Runner(
        agent=_agent,
        app_name="commitcoach-eval",
        session_service=_session_service,
    )


async def run_commitcoach(goal: str) -> str:
    """Run CommitCoach on a single goal."""
    global _runner, _session_service
    
    session = await _session_service.create_session(
        app_name="commitcoach-eval",
        user_id="eval-user",
    )
    
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=goal)]
    )
    
    response = ""
    async for event in _runner.run_async(
        user_id="eval-user",
        session_id=session.id,
        new_message=user_content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, 'text') and part.text:
                    response += part.text
    
    return response


@track(name="commitcoach_evaluation")
def evaluate_single_goal(goal_data: dict) -> dict:
    """Evaluate CommitCoach on a single goal."""
    goal = goal_data["goal"]
    category = goal_data["category"]
    goal_id = goal_data["id"]
    
    # Get constraints
    minutes = goal_data.get("constraint", {}).get("minutes_per_day", 30)
    days = goal_data.get("constraint", {}).get("days_per_week", 5)
    
    # Run CommitCoach
    response = asyncio.run(run_commitcoach(goal))
    
    # Evaluate response
    eval_results = evaluate_response(response, minutes_per_day=minutes, days_per_week=days)
    
    return {
        "goal_id": goal_id,
        "category": category,
        "goal": goal,
        "response": response,
        "scores": eval_results,
        "overall_score": eval_results["overall_score"],
    }


async def run_batch_evaluation(goals: list[dict], batch_name: str = "default"):
    """Run evaluation on a batch of goals."""
    print(f"\n📊 Running evaluation batch: {batch_name}")
    print(f"   Goals to evaluate: {len(goals)}")
    print("-" * 50)
    
    setup_agent()
    
    results = []
    
    for i, goal_data in enumerate(goals):
        print(f"\n[{i+1}/{len(goals)}] Evaluating: {goal_data['id']}")
        print(f"   Goal: {goal_data['goal'][:60]}...")
        
        start = time.time()
        
        try:
            result = evaluate_single_goal(goal_data)
            duration = time.time() - start
            
            print(f"   ✅ Score: {result['overall_score']:.2f} ({duration:.1f}s)")
            results.append(result)
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            results.append({
                "goal_id": goal_data["id"],
                "error": str(e),
                "overall_score": 0,
            })
        
        # Small delay to avoid rate limits
        await asyncio.sleep(1)
    
    # Flush traces
    _tracer.flush()
    
    return results


def summarize_results(results: list[dict]):
    """Print summary of evaluation results."""
    print("\n" + "=" * 70)
    print("📈 EVALUATION SUMMARY")
    print("=" * 70)
    
    # Filter successful results
    successful = [r for r in results if "error" not in r]
    errors = [r for r in results if "error" in r]
    
    print(f"\n✅ Successful: {len(successful)}/{len(results)}")
    print(f"❌ Errors: {len(errors)}")
    
    if not successful:
        return
    
    # Overall score
    overall_scores = [r["overall_score"] for r in successful]
    avg_overall = sum(overall_scores) / len(overall_scores)
    print(f"\n📊 Average Overall Score: {avg_overall:.2f}")
    
    # Per-metric averages
    print("\n📋 Per-Metric Averages:")
    metric_names = list(successful[0]["scores"].keys())
    metric_names.remove("overall_score")
    
    for metric in metric_names:
        scores = [r["scores"][metric]["score"] for r in successful]
        avg = sum(scores) / len(scores)
        emoji = "✅" if avg >= 0.7 else "⚠️" if avg >= 0.4 else "❌"
        print(f"   {emoji} {metric}: {avg:.2f}")
    
    # Per-category averages
    print("\n📂 Per-Category Averages:")
    categories = set(r["category"] for r in successful)
    for category in sorted(categories):
        cat_results = [r for r in successful if r["category"] == category]
        cat_avg = sum(r["overall_score"] for r in cat_results) / len(cat_results)
        print(f"   {category}: {cat_avg:.2f} ({len(cat_results)} goals)")
    
    # Best and worst
    best = max(successful, key=lambda r: r["overall_score"])
    worst = min(successful, key=lambda r: r["overall_score"])
    
    print(f"\n🏆 Best: {best['goal_id']} ({best['overall_score']:.2f})")
    print(f"   Goal: {best['goal'][:50]}...")
    
    print(f"\n💔 Worst: {worst['goal_id']} ({worst['overall_score']:.2f})")
    print(f"   Goal: {worst['goal'][:50]}...")


async def main():
    """Run the evaluation demo."""
    print("\n" + "=" * 70)
    print("🎯 CommitCoach Evaluation Runner")
    print("=" * 70)
    
    # Configure Opik
    opik.configure(
        api_key=os.getenv("OPIK_API_KEY"),
        workspace=os.getenv("OPIK_WORKSPACE"),
    )
    
    # Get demo goals (smaller set for quick evaluation)
    goals = get_demo_goals()
    
    print(f"\n📝 Testing with {len(goals)} representative goals:")
    for g in goals:
        print(f"   - [{g['category']}] {g['goal'][:50]}...")
    
    # Run evaluation
    results = await run_batch_evaluation(goals, batch_name="demo-evaluation")
    
    # Summarize
    summarize_results(results)
    
    print("\n✅ Evaluation Complete!")
    print("\n📊 View detailed traces and metrics at: https://www.comet.com/opik")
    print("   Project: commitcoach-eval")


if __name__ == "__main__":
    asyncio.run(main())
