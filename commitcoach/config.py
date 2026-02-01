"""
CommitCoach Configuration
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class CommitCoachConfig:
    """Configuration for CommitCoach agents."""
    
    # Model settings - using native Gemini model format
    model_name: str = "gemini-2.0-flash"
    
    # Anti-Rabbit-Hole Contract
    max_clarifying_questions: int = 3
    max_planning_time_seconds: int = 90
    
    # Default constraints (used when user doesn't specify)
    default_minutes_per_day: int = 30
    default_days_per_week: int = 5
    default_deadline_days: int = 7
    
    # Plan settings
    plan_duration_days: int = 7
    min_task_duration_minutes: int = 10
    max_tasks_per_day: int = 3
    
    # MVD (Minimum Viable Day) settings
    mvd_percentage: float = 0.33  # 33% of normal day
    
    # Paths
    data_dir: str = "data"
    tasks_file: str = "tasks.json"
    progress_file: str = "progress.json"
    
    # Opik settings
    opik_project_name: str = "commitcoach"
    
    @classmethod
    def from_env(cls) -> "CommitCoachConfig":
        """Create config from environment variables."""
        return cls(
            model_name=os.getenv("MODEL_NAME", "gemini-2.0-flash"),
            opik_project_name=os.getenv("OPIK_PROJECT_NAME", "commitcoach"),
        )


# Global config instance
config = CommitCoachConfig.from_env()
