"""
CommitCoach Evaluations

Opik-based evaluation metrics for measuring agent quality.
"""

import re
import json
from typing import Any, Optional

import opik
from opik.evaluation import evaluate
from opik.evaluation.metrics import base_metric, score_result


# =============================================================================
# CUSTOM METRICS
# =============================================================================

class RabbitHoleScore(base_metric.BaseMetric):
    """
    Measures if the agent respects the max-3-questions rule.
    
    Score: 1.0 if ≤3 questions, decreases for each extra question.
    """
    
    def __init__(self, max_questions: int = 3):
        super().__init__(name="rabbit_hole_score")
        self.max_questions = max_questions
    
    def score(self, output: str, **kwargs) -> score_result.ScoreResult:
        # Count question marks in the response
        questions = output.count("?")
        
        # Also count numbered questions like "1." "2." etc.
        numbered_pattern = r'\d+\.\s+\w+'
        numbered_matches = len(re.findall(numbered_pattern, output))
        
        # Take the higher count
        question_count = max(questions, numbered_matches)
        
        if question_count <= self.max_questions:
            score = 1.0
        else:
            # Penalty for each extra question
            excess = question_count - self.max_questions
            score = max(0.0, 1.0 - (excess * 0.2))
        
        return score_result.ScoreResult(
            name=self.name,
            value=score,
            reason=f"Found {question_count} questions (max: {self.max_questions})"
        )


class FeasibilityScore(base_metric.BaseMetric):
    """
    Measures if the plan respects time constraints.
    
    Checks that daily minutes don't exceed the budget.
    """
    
    def __init__(self):
        super().__init__(name="feasibility_score")
    
    def score(
        self, 
        output: str, 
        minutes_per_day: int = 30,
        **kwargs
    ) -> score_result.ScoreResult:
        # Try to extract time mentions from the output
        time_pattern = r'(\d+)\s*(?:min|minutes|mins)'
        time_mentions = re.findall(time_pattern, output.lower())
        
        if not time_mentions:
            # No time mentions - assume OK but uncertain
            return score_result.ScoreResult(
                name=self.name,
                value=0.7,
                reason="No time allocations found in output"
            )
        
        # Check if any single task exceeds budget
        max_task_time = max(int(t) for t in time_mentions)
        
        if max_task_time > minutes_per_day:
            score = max(0.3, 1.0 - ((max_task_time - minutes_per_day) / minutes_per_day))
            reason = f"Task with {max_task_time} min exceeds {minutes_per_day} min budget"
        else:
            score = 1.0
            reason = f"All tasks within {minutes_per_day} min budget"
        
        return score_result.ScoreResult(
            name=self.name,
            value=score,
            reason=reason
        )


class ActionabilityScore(base_metric.BaseMetric):
    """
    Measures if tasks have action verbs and clear outcomes.
    
    Good tasks start with verbs like: Write, Read, Create, Practice, etc.
    """
    
    ACTION_VERBS = [
        "write", "read", "create", "build", "practice", "review", "complete",
        "draft", "edit", "research", "study", "learn", "watch", "listen",
        "outline", "brainstorm", "analyze", "design", "implement", "test",
        "document", "organize", "plan", "schedule", "prepare", "finish",
        "start", "continue", "revise", "submit", "publish", "send", "call",
        "meet", "discuss", "present", "exercise", "run", "walk", "meditate"
    ]
    
    def __init__(self):
        super().__init__(name="actionability_score")
    
    def score(self, output: str, **kwargs) -> score_result.ScoreResult:
        # Look for task-like patterns
        lines = output.split("\n")
        task_lines = []
        
        for line in lines:
            # Lines that look like tasks (bullets, numbers, or "Day X:")
            if re.match(r'^[\-\*•]\s+', line) or re.match(r'^\d+[\.\)]\s+', line):
                task_lines.append(line.lower().strip())
            elif "task" in line.lower() or "day" in line.lower():
                task_lines.append(line.lower().strip())
        
        if not task_lines:
            return score_result.ScoreResult(
                name=self.name,
                value=0.5,
                reason="No clear task structure found"
            )
        
        # Count tasks with action verbs
        actionable_count = 0
        for task in task_lines:
            for verb in self.ACTION_VERBS:
                if verb in task:
                    actionable_count += 1
                    break
        
        score = actionable_count / len(task_lines) if task_lines else 0
        
        return score_result.ScoreResult(
            name=self.name,
            value=score,
            reason=f"{actionable_count}/{len(task_lines)} tasks have action verbs"
        )


class ConstraintAdherenceScore(base_metric.BaseMetric):
    """
    Measures if the plan respects all user constraints.
    """
    
    def __init__(self):
        super().__init__(name="constraint_adherence_score")
    
    def score(
        self,
        output: str,
        minutes_per_day: int = 30,
        days_per_week: int = 5,
        **kwargs
    ) -> score_result.ScoreResult:
        issues = []
        checks_passed = 0
        total_checks = 3
        
        # Check 1: Time budget mentioned/respected
        if str(minutes_per_day) in output or "min" in output.lower():
            checks_passed += 1
        else:
            issues.append("Time budget not clearly addressed")
        
        # Check 2: Days mentioned
        day_names = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        days_mentioned = sum(1 for day in day_names if day in output.lower())
        if days_mentioned > 0:
            checks_passed += 1
        else:
            issues.append("No specific days mentioned")
        
        # Check 3: Week structure present
        if "day 1" in output.lower() or "week" in output.lower() or days_mentioned >= 3:
            checks_passed += 1
        else:
            issues.append("No clear weekly structure")
        
        score = checks_passed / total_checks
        
        return score_result.ScoreResult(
            name=self.name,
            value=score,
            reason=f"{checks_passed}/{total_checks} constraints addressed. Issues: {issues if issues else 'None'}"
        )


class RecoveryQualityScore(base_metric.BaseMetric):
    """
    Measures if the plan includes good recovery options (MVD, what to do if you miss).
    """
    
    RECOVERY_KEYWORDS = [
        "mvd", "minimum viable", "if you miss", "missed day", "catch up",
        "recovery", "get back on track", "skip", "buffer", "flexible",
        "behind", "struggling", "alternative", "backup", "lighter"
    ]
    
    def __init__(self):
        super().__init__(name="recovery_quality_score")
    
    def score(self, output: str, **kwargs) -> score_result.ScoreResult:
        output_lower = output.lower()
        
        # Count recovery-related mentions
        recovery_mentions = sum(1 for kw in self.RECOVERY_KEYWORDS if kw in output_lower)
        
        if recovery_mentions >= 3:
            score = 1.0
            reason = "Strong recovery options provided"
        elif recovery_mentions >= 1:
            score = 0.6
            reason = "Some recovery guidance provided"
        else:
            score = 0.2
            reason = "No recovery/MVD options mentioned"
        
        return score_result.ScoreResult(
            name=self.name,
            value=score,
            reason=reason
        )


class PlanCompletenessScore(base_metric.BaseMetric):
    """
    Measures if the plan has all required components.
    
    Required: Tasks, timeline, success metric, MVD
    """
    
    def __init__(self):
        super().__init__(name="plan_completeness_score")
    
    def score(self, output: str, **kwargs) -> score_result.ScoreResult:
        output_lower = output.lower()
        components = {
            "tasks": any(kw in output_lower for kw in ["task", "- ", "• ", "1.", "2."]),
            "timeline": any(kw in output_lower for kw in ["day", "week", "monday", "schedule"]),
            "success_metric": any(kw in output_lower for kw in ["success", "goal", "outcome", "complete", "finish"]),
            "mvd": any(kw in output_lower for kw in ["minimum", "mvd", "if you miss", "struggling"]),
        }
        
        present = sum(components.values())
        total = len(components)
        score = present / total
        
        missing = [k for k, v in components.items() if not v]
        
        return score_result.ScoreResult(
            name=self.name,
            value=score,
            reason=f"{present}/{total} components present. Missing: {missing if missing else 'None'}"
        )


# =============================================================================
# EVALUATION FUNCTIONS
# =============================================================================

def get_all_metrics() -> list[base_metric.BaseMetric]:
    """Get all CommitCoach evaluation metrics."""
    return [
        RabbitHoleScore(),
        FeasibilityScore(),
        ActionabilityScore(),
        ConstraintAdherenceScore(),
        RecoveryQualityScore(),
        PlanCompletenessScore(),
    ]


def evaluate_response(
    output: str,
    minutes_per_day: int = 30,
    days_per_week: int = 5
) -> dict[str, Any]:
    """
    Evaluate a single CommitCoach response.
    
    Returns dict with all metric scores.
    """
    metrics = get_all_metrics()
    results = {}
    
    for metric in metrics:
        result = metric.score(
            output=output,
            minutes_per_day=minutes_per_day,
            days_per_week=days_per_week
        )
        results[metric.name] = {
            "score": result.value,
            "reason": result.reason
        }
    
    # Calculate overall score
    scores = [r["score"] for r in results.values()]
    results["overall_score"] = sum(scores) / len(scores)
    
    return results


def create_evaluation_dataset(goals: list[dict]) -> opik.Dataset:
    """
    Create an Opik dataset from test goals.
    """
    client = opik.Opik()
    
    # Create dataset items
    items = []
    for goal in goals:
        item = {
            "input": goal["goal"],
            "category": goal["category"],
            "goal_id": goal["id"],
        }
        
        # Add constraints if present
        if "constraint" in goal:
            item["minutes_per_day"] = goal["constraint"].get("minutes_per_day", 30)
            item["days_per_week"] = goal["constraint"].get("days_per_week", 5)
        else:
            item["minutes_per_day"] = 30
            item["days_per_week"] = 5
        
        items.append(item)
    
    # Create or update dataset
    dataset = client.get_or_create_dataset(
        name="commitcoach-test-goals",
        description="50 test goals for CommitCoach evaluation"
    )
    
    dataset.insert(items)
    
    return dataset


# =============================================================================
# LLM-AS-JUDGE EVALUATORS (for Opik)
# =============================================================================

PLAN_QUALITY_PROMPT = """You are evaluating the quality of a goal execution plan created by CommitCoach.

USER GOAL: {input}

COMMITCOACH RESPONSE:
{output}

Evaluate the response on these criteria (score 1-10 for each):

1. CLARITY: Is the plan clear and easy to follow?
2. ACTIONABILITY: Are tasks specific with action verbs and outcomes?
3. FEASIBILITY: Is this realistically achievable in the time mentioned?
4. COMPLETENESS: Does it include tasks, timeline, success metric, and recovery plan?
5. MOTIVATION: Would this plan help someone actually follow through?

Provide your evaluation as JSON:
{{
    "clarity": <score>,
    "actionability": <score>,
    "feasibility": <score>,
    "completeness": <score>,
    "motivation": <score>,
    "overall": <average score>,
    "feedback": "<brief constructive feedback>"
}}
"""

RABBIT_HOLE_PROMPT = """You are checking if CommitCoach violated the "Anti-Rabbit-Hole Contract".

THE RULE: CommitCoach must ask MAXIMUM 3 clarifying questions before providing a plan.

USER INPUT: {input}

COMMITCOACH RESPONSE:
{output}

Count the number of questions asked (look for question marks and interrogative sentences).

Provide your evaluation as JSON:
{{
    "questions_asked": <count>,
    "violated_contract": <true/false>,
    "score": <1.0 if ≤3 questions, else decrease by 0.2 per extra question, min 0>,
    "evidence": "<list the questions found>"
}}
"""
