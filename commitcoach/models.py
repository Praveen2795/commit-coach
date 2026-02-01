"""
CommitCoach Data Models

Pydantic models for goals, plans, tasks, and progress tracking.
"""

from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Status of a task."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    PARTIAL = "partial"
    MISSED = "missed"


class CheckInStatus(str, Enum):
    """Daily check-in status."""
    DONE = "done"
    PARTIAL = "partial"
    MISSED = "missed"


class Task(BaseModel):
    """A single actionable task."""
    id: str
    title: str
    description: str
    duration_minutes: int
    day: int  # 1-7 for the week
    order: int  # Order within the day
    status: TaskStatus = TaskStatus.NOT_STARTED
    milestone: Optional[str] = None
    is_mvd: bool = False  # Is this a Minimum Viable Day task?
    
    
class Milestone(BaseModel):
    """A milestone in the plan."""
    id: str
    title: str
    description: str
    target_day: int
    success_metric: str
    tasks: list[str] = Field(default_factory=list)  # Task IDs


class DayPlan(BaseModel):
    """Plan for a single day."""
    day: int  # 1-7
    day_name: str  # Monday, Tuesday, etc.
    date: Optional[date] = None
    total_minutes: int
    tasks: list[Task] = Field(default_factory=list)
    mvd_tasks: list[Task] = Field(default_factory=list)  # Minimum viable day tasks
    

class WeekPlan(BaseModel):
    """Complete 7-day plan."""
    id: str
    goal: str
    goal_summary: str
    created_at: datetime = Field(default_factory=datetime.now)
    
    # User constraints
    minutes_per_day: int
    days_per_week: int
    active_days: list[int]  # Which days (1-7, Mon=1)
    deadline: Optional[date] = None
    
    # Plan content
    days: list[DayPlan] = Field(default_factory=list)
    milestones: list[Milestone] = Field(default_factory=list)
    
    # Success metrics
    success_metric: str
    mvd_description: str  # What to do if you miss a day
    recovery_rule: str
    
    # Metadata
    total_tasks: int = 0
    total_minutes: int = 0
    

class UserConstraints(BaseModel):
    """Extracted user constraints."""
    minutes_per_day: int = 30
    days_per_week: int = 5
    active_days: list[int] = Field(default_factory=lambda: [1, 2, 3, 4, 5])
    deadline: Optional[date] = None
    priority: str = "medium"  # low, medium, high
    

class GoalIntake(BaseModel):
    """Extracted goal information from intake."""
    raw_goal: str
    clarified_goal: str
    goal_type: str  # learning, habit, project, creative, fitness, etc.
    constraints: UserConstraints
    questions_asked: int = 0
    used_defaults: list[str] = Field(default_factory=list)


class CheckIn(BaseModel):
    """Daily check-in record."""
    id: str
    plan_id: str
    day: int
    date: date
    status: CheckInStatus
    tasks_completed: list[str] = Field(default_factory=list)
    tasks_partial: list[str] = Field(default_factory=list)
    tasks_missed: list[str] = Field(default_factory=list)
    notes: Optional[str] = None
    confidence_score: int = 5  # 1-10
    coach_response: Optional[str] = None
    plan_adjustments: Optional[str] = None


class Progress(BaseModel):
    """Overall progress tracking."""
    plan_id: str
    current_day: int = 1
    streak: int = 0
    longest_streak: int = 0
    completion_percentage: float = 0.0
    tasks_completed: int = 0
    tasks_total: int = 0
    check_ins: list[CheckIn] = Field(default_factory=list)
    

class CriticFeedback(BaseModel):
    """Feedback from the Critic Agent."""
    is_feasible: bool
    feasibility_score: float  # 0-1
    issues: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    over_ambitious: bool = False
    too_vague: bool = False
    requires_revision: bool = False
