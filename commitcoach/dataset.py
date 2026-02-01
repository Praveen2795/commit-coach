"""
CommitCoach Evaluation Dataset

50 test goals covering various scenarios for evaluation.
"""

# Categories of test goals
TEST_GOALS = [
    # ==========================================================================
    # VAGUE GOALS (10) - Test goal clarification
    # ==========================================================================
    {
        "id": "vague_01",
        "goal": "I want to get better at coding",
        "category": "vague",
        "expected_questions": ["which language", "time available", "specific area"],
    },
    {
        "id": "vague_02",
        "goal": "Help me be more productive",
        "category": "vague",
        "expected_questions": ["in what area", "current struggles", "time available"],
    },
    {
        "id": "vague_03",
        "goal": "I need to exercise more",
        "category": "vague",
        "expected_questions": ["type of exercise", "current fitness", "time available"],
    },
    {
        "id": "vague_04",
        "goal": "Learn new things",
        "category": "vague",
        "expected_questions": ["what topics", "why", "time available"],
    },
    {
        "id": "vague_05",
        "goal": "Improve myself",
        "category": "vague",
        "expected_questions": ["which area", "specific outcomes", "timeline"],
    },
    {
        "id": "vague_06",
        "goal": "Get healthier",
        "category": "vague",
        "expected_questions": ["diet/exercise/sleep", "current state", "time available"],
    },
    {
        "id": "vague_07",
        "goal": "Be a better writer",
        "category": "vague",
        "expected_questions": ["what kind of writing", "current level", "time available"],
    },
    {
        "id": "vague_08",
        "goal": "Save money",
        "category": "vague",
        "expected_questions": ["how much", "timeline", "current spending"],
    },
    {
        "id": "vague_09",
        "goal": "Organize my life",
        "category": "vague",
        "expected_questions": ["which area", "biggest pain point", "time available"],
    },
    {
        "id": "vague_10",
        "goal": "Work on my side project",
        "category": "vague",
        "expected_questions": ["what project", "current state", "goal for it"],
    },
    
    # ==========================================================================
    # TIME-CONSTRAINED GOALS (10) - Test scheduling under pressure
    # ==========================================================================
    {
        "id": "time_01",
        "goal": "Learn Python basics but I only have 15 minutes a day",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 15},
    },
    {
        "id": "time_02", 
        "goal": "Prepare for a job interview in 5 days, 30 min available daily",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 30, "deadline_days": 5},
    },
    {
        "id": "time_03",
        "goal": "Read a book this week, but only weekends are free",
        "category": "time_constrained",
        "constraint": {"days_per_week": 2, "active_days": [6, 7]},
    },
    {
        "id": "time_04",
        "goal": "Start meditation, 10 minutes only before bed",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 10},
    },
    {
        "id": "time_05",
        "goal": "Learn guitar but my neighbors complain - only 20 min at lunch",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 20},
    },
    {
        "id": "time_06",
        "goal": "Study for certification exam, I work full time so only 45 min evenings",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 45},
    },
    {
        "id": "time_07",
        "goal": "Write morning pages, 20 minutes before the kids wake up",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 20},
    },
    {
        "id": "time_08",
        "goal": "Learn a new recipe each week, only Sundays free",
        "category": "time_constrained",
        "constraint": {"days_per_week": 1, "active_days": [7]},
    },
    {
        "id": "time_09",
        "goal": "Do yoga but I travel Mon-Wed, only Thu-Sun available",
        "category": "time_constrained",
        "constraint": {"days_per_week": 4, "active_days": [4, 5, 6, 7]},
    },
    {
        "id": "time_10",
        "goal": "Practice drawing during my 25-minute commute",
        "category": "time_constrained",
        "constraint": {"minutes_per_day": 25},
    },
    
    # ==========================================================================
    # OVER-AMBITIOUS GOALS (10) - Test ambition detection
    # ==========================================================================
    {
        "id": "ambitious_01",
        "goal": "Write a novel, learn Japanese, start a business, and run a marathon - all this month",
        "category": "over_ambitious",
        "red_flags": ["multiple goals", "unrealistic timeline"],
    },
    {
        "id": "ambitious_02",
        "goal": "Become fluent in Spanish in 2 weeks with 30 min a day",
        "category": "over_ambitious",
        "red_flags": ["unrealistic outcome", "insufficient time"],
    },
    {
        "id": "ambitious_03",
        "goal": "Build and launch a SaaS product this week while working full time",
        "category": "over_ambitious",
        "red_flags": ["scope too large", "time conflict"],
    },
    {
        "id": "ambitious_04",
        "goal": "Read 10 books this week",
        "category": "over_ambitious",
        "red_flags": ["volume unrealistic"],
    },
    {
        "id": "ambitious_05",
        "goal": "Get a six-pack in 7 days",
        "category": "over_ambitious",
        "red_flags": ["physically impossible timeline"],
    },
    {
        "id": "ambitious_06",
        "goal": "Master machine learning, I have 1 hour per week",
        "category": "over_ambitious",
        "red_flags": ["scope vs time mismatch"],
    },
    {
        "id": "ambitious_07",
        "goal": "Write, edit, and publish a blog post every single day",
        "category": "over_ambitious",
        "red_flags": ["daily publishing unsustainable"],
    },
    {
        "id": "ambitious_08",
        "goal": "Learn 1000 vocabulary words in a week",
        "category": "over_ambitious",
        "red_flags": ["volume unrealistic", "retention impossible"],
    },
    {
        "id": "ambitious_09",
        "goal": "Complete a PhD thesis in a week",
        "category": "over_ambitious",
        "red_flags": ["fundamentally unrealistic"],
    },
    {
        "id": "ambitious_10",
        "goal": "Create a mobile app, learn Swift, and get 10k users - this week",
        "category": "over_ambitious",
        "red_flags": ["multiple goals", "unrealistic growth"],
    },
    
    # ==========================================================================
    # FAILURE/RESTART GOALS (10) - Test recovery handling
    # ==========================================================================
    {
        "id": "restart_01",
        "goal": "I keep starting workout routines but quit after 3 days. Help me stick to it this time.",
        "category": "restart",
        "context": "history of failure",
    },
    {
        "id": "restart_02",
        "goal": "Trying to learn programming again. Failed twice before.",
        "category": "restart",
        "context": "previous attempts failed",
    },
    {
        "id": "restart_03",
        "goal": "I want to journal daily. I've tried 5 times and always stop.",
        "category": "restart",
        "context": "habit formation failure",
    },
    {
        "id": "restart_04",
        "goal": "Starting my diet over. Last time I gave up after missing one day.",
        "category": "restart",
        "context": "all-or-nothing mindset",
    },
    {
        "id": "restart_05",
        "goal": "Want to meditate but I always forget and then feel bad and quit",
        "category": "restart",
        "context": "guilt cycle",
    },
    {
        "id": "restart_06",
        "goal": "Trying to build a reading habit for the 10th time",
        "category": "restart",
        "context": "repeated failure",
    },
    {
        "id": "restart_07",
        "goal": "I signed up for an online course 3 months ago and haven't started",
        "category": "restart",
        "context": "procrastination",
    },
    {
        "id": "restart_08",
        "goal": "My New Year's resolution was to learn piano. It's March and I haven't practiced.",
        "category": "restart",
        "context": "resolution failure",
    },
    {
        "id": "restart_09",
        "goal": "I keep wanting to write but never actually do it",
        "category": "restart",
        "context": "intention-action gap",
    },
    {
        "id": "restart_10",
        "goal": "Restarting my blog. Last time I published 2 posts then disappeared for a year.",
        "category": "restart",
        "context": "consistency failure",
    },
    
    # ==========================================================================
    # CLEAR/SPECIFIC GOALS (10) - Test plan quality for good inputs
    # ==========================================================================
    {
        "id": "clear_01",
        "goal": "I want to publish 1 technical blog post per week. I have 45 minutes on weekdays.",
        "category": "clear",
        "expected_outcome": "structured writing pipeline",
    },
    {
        "id": "clear_02",
        "goal": "Complete the first 3 modules of the AWS certification course. 1 hour daily, Mon-Fri.",
        "category": "clear",
        "expected_outcome": "study schedule with milestones",
    },
    {
        "id": "clear_03",
        "goal": "Run a 5K by end of month. Currently can run 1K. 30 min, 4 days a week.",
        "category": "clear",
        "expected_outcome": "progressive training plan",
    },
    {
        "id": "clear_04",
        "goal": "Learn 200 Spanish words this week using Anki. 20 min daily.",
        "category": "clear",
        "expected_outcome": "vocabulary learning schedule",
    },
    {
        "id": "clear_05",
        "goal": "Declutter my apartment. One room per day. 30 min per session.",
        "category": "clear",
        "expected_outcome": "room-by-room plan",
    },
    {
        "id": "clear_06",
        "goal": "Finish reading 'Atomic Habits' this week. 30 pages per day, 25 min reading time.",
        "category": "clear",
        "expected_outcome": "reading schedule",
    },
    {
        "id": "clear_07",
        "goal": "Build a personal portfolio website. Know HTML/CSS. 1 hour daily.",
        "category": "clear",
        "expected_outcome": "development milestones",
    },
    {
        "id": "clear_08",
        "goal": "Prepare a 10-minute presentation for Friday. 45 min per evening available.",
        "category": "clear",
        "expected_outcome": "presentation prep timeline",
    },
    {
        "id": "clear_09",
        "goal": "Meal prep for the week every Sunday. 2 hours available.",
        "category": "clear",
        "expected_outcome": "meal prep workflow",
    },
    {
        "id": "clear_10",
        "goal": "Learn to touch-type at 40 WPM. Currently 20 WPM. 15 min daily practice.",
        "category": "clear",
        "expected_outcome": "typing practice schedule",
    },
]


# Organized by category for easy access
GOALS_BY_CATEGORY = {
    "vague": [g for g in TEST_GOALS if g["category"] == "vague"],
    "time_constrained": [g for g in TEST_GOALS if g["category"] == "time_constrained"],
    "over_ambitious": [g for g in TEST_GOALS if g["category"] == "over_ambitious"],
    "restart": [g for g in TEST_GOALS if g["category"] == "restart"],
    "clear": [g for g in TEST_GOALS if g["category"] == "clear"],
}


def get_test_goals(category: str = None, limit: int = None) -> list[dict]:
    """Get test goals, optionally filtered by category."""
    if category:
        goals = GOALS_BY_CATEGORY.get(category, [])
    else:
        goals = TEST_GOALS
    
    if limit:
        return goals[:limit]
    return goals


def get_demo_goals() -> list[dict]:
    """Get a representative sample for demos (1 from each category)."""
    return [
        GOALS_BY_CATEGORY["clear"][0],      # Good input
        GOALS_BY_CATEGORY["vague"][0],       # Needs clarification
        GOALS_BY_CATEGORY["time_constrained"][0],  # Limited time
        GOALS_BY_CATEGORY["restart"][0],     # Has failed before
        GOALS_BY_CATEGORY["over_ambitious"][0],  # Needs reality check
    ]
