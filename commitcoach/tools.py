"""
CommitCoach Tools

Tools for calendar allocation, task storage, and progress tracking.
"""

import json
import os
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from .config import config
from .models import (
    CheckIn, CheckInStatus, DayPlan, Milestone, Progress,
    Task, TaskStatus, WeekPlan, UserConstraints
)


# =============================================================================
# TASK STORE
# =============================================================================

class TaskStore:
    """JSON-based task storage."""
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or config.data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_file = self.data_dir / config.tasks_file
        self._tasks: dict[str, Task] = {}
        self._plans: dict[str, WeekPlan] = {}
        self._load()
    
    def _load(self):
        """Load tasks from file."""
        if self.tasks_file.exists():
            with open(self.tasks_file, 'r') as f:
                data = json.load(f)
                self._tasks = {k: Task(**v) for k, v in data.get('tasks', {}).items()}
                self._plans = {k: WeekPlan(**v) for k, v in data.get('plans', {}).items()}
    
    def _save(self):
        """Save tasks to file."""
        data = {
            'tasks': {k: v.model_dump() for k, v in self._tasks.items()},
            'plans': {k: v.model_dump() for k, v in self._plans.items()}
        }
        with open(self.tasks_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def save_plan(self, plan: WeekPlan) -> str:
        """Save a week plan."""
        self._plans[plan.id] = plan
        for day in plan.days:
            for task in day.tasks:
                self._tasks[task.id] = task
        self._save()
        return plan.id
    
    def get_plan(self, plan_id: str) -> Optional[WeekPlan]:
        """Get a plan by ID."""
        return self._plans.get(plan_id)
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """Get a task by ID."""
        return self._tasks.get(task_id)
    
    def update_task_status(self, task_id: str, status: TaskStatus) -> bool:
        """Update a task's status."""
        if task_id in self._tasks:
            self._tasks[task_id].status = status
            self._save()
            return True
        return False
    
    def get_tasks_for_day(self, plan_id: str, day: int) -> list[Task]:
        """Get all tasks for a specific day."""
        plan = self.get_plan(plan_id)
        if plan and 0 < day <= len(plan.days):
            return plan.days[day - 1].tasks
        return []
    
    def get_latest_plan(self) -> Optional[WeekPlan]:
        """Get the most recent plan."""
        if not self._plans:
            return None
        return max(self._plans.values(), key=lambda p: p.created_at)


# =============================================================================
# PROGRESS TRACKER
# =============================================================================

class ProgressTracker:
    """Track progress and streaks."""
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or config.data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.progress_file = self.data_dir / config.progress_file
        self._progress: dict[str, Progress] = {}
        self._load()
    
    def _load(self):
        """Load progress from file."""
        if self.progress_file.exists():
            with open(self.progress_file, 'r') as f:
                data = json.load(f)
                self._progress = {k: Progress(**v) for k, v in data.items()}
    
    def _save(self):
        """Save progress to file."""
        data = {k: v.model_dump() for k, v in self._progress.items()}
        with open(self.progress_file, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def init_progress(self, plan: WeekPlan) -> Progress:
        """Initialize progress for a plan."""
        total_tasks = sum(len(day.tasks) for day in plan.days)
        progress = Progress(
            plan_id=plan.id,
            tasks_total=total_tasks
        )
        self._progress[plan.id] = progress
        self._save()
        return progress
    
    def get_progress(self, plan_id: str) -> Optional[Progress]:
        """Get progress for a plan."""
        return self._progress.get(plan_id)
    
    def record_checkin(self, plan_id: str, checkin: CheckIn) -> Progress:
        """Record a daily check-in and update progress."""
        progress = self.get_progress(plan_id)
        if not progress:
            raise ValueError(f"No progress found for plan {plan_id}")
        
        # Add check-in
        progress.check_ins.append(checkin)
        progress.current_day = checkin.day + 1
        
        # Update completed tasks
        progress.tasks_completed += len(checkin.tasks_completed)
        
        # Update streak
        if checkin.status == CheckInStatus.DONE:
            progress.streak += 1
            progress.longest_streak = max(progress.streak, progress.longest_streak)
        elif checkin.status == CheckInStatus.MISSED:
            progress.streak = 0
        # Partial keeps streak but doesn't add
        
        # Update completion percentage
        if progress.tasks_total > 0:
            progress.completion_percentage = (
                progress.tasks_completed / progress.tasks_total * 100
            )
        
        self._save()
        return progress
    
    def get_stats(self, plan_id: str) -> dict:
        """Get stats for display."""
        progress = self.get_progress(plan_id)
        if not progress:
            return {}
        
        return {
            "current_day": progress.current_day,
            "streak": progress.streak,
            "longest_streak": progress.longest_streak,
            "completion_percentage": round(progress.completion_percentage, 1),
            "tasks_completed": progress.tasks_completed,
            "tasks_total": progress.tasks_total,
            "check_ins_count": len(progress.check_ins)
        }


# =============================================================================
# CALENDAR ALLOCATOR
# =============================================================================

class CalendarAllocator:
    """Allocate tasks to days respecting constraints."""
    
    def __init__(self):
        self.buffer_percentage = 0.2  # 20% buffer
    
    def allocate(
        self,
        tasks: list[Task],
        constraints: UserConstraints,
        start_date: Optional[date] = None
    ) -> list[DayPlan]:
        """Allocate tasks to a 7-day schedule."""
        start = start_date or date.today()
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        # Calculate available time per day (with buffer)
        available_minutes = int(constraints.minutes_per_day * (1 - self.buffer_percentage))
        
        # Create day plans
        day_plans: list[DayPlan] = []
        
        for day_num in range(1, 8):
            day_date = start + timedelta(days=day_num - 1)
            weekday = day_date.weekday() + 1  # Monday = 1
            day_name = day_names[weekday - 1]
            
            # Check if this is an active day
            is_active = weekday in constraints.active_days
            
            day_plan = DayPlan(
                day=day_num,
                day_name=day_name,
                date=day_date,
                total_minutes=available_minutes if is_active else 0,
                tasks=[],
                mvd_tasks=[]
            )
            day_plans.append(day_plan)
        
        # Allocate tasks to days
        for task in tasks:
            if 1 <= task.day <= 7:
                day_plan = day_plans[task.day - 1]
                day_plan.tasks.append(task)
                
                # Create MVD version if task is important
                if task.duration_minutes > 15:
                    mvd_task = Task(
                        id=f"{task.id}_mvd",
                        title=f"[MVD] {task.title}",
                        description=f"Minimum version: {task.description[:50]}...",
                        duration_minutes=int(task.duration_minutes * config.mvd_percentage),
                        day=task.day,
                        order=task.order,
                        is_mvd=True
                    )
                    day_plan.mvd_tasks.append(mvd_task)
        
        return day_plans
    
    def validate_allocation(
        self,
        day_plans: list[DayPlan],
        constraints: UserConstraints
    ) -> tuple[bool, list[str]]:
        """Validate that allocation respects constraints."""
        issues = []
        
        for day_plan in day_plans:
            if day_plan.total_minutes == 0:
                continue  # Inactive day
                
            allocated = sum(t.duration_minutes for t in day_plan.tasks)
            if allocated > constraints.minutes_per_day:
                issues.append(
                    f"Day {day_plan.day} ({day_plan.day_name}): "
                    f"{allocated} min allocated, budget is {constraints.minutes_per_day} min"
                )
        
        return len(issues) == 0, issues
    
    def rebalance(
        self,
        day_plans: list[DayPlan],
        constraints: UserConstraints
    ) -> list[DayPlan]:
        """Attempt to rebalance overloaded days."""
        for i, day_plan in enumerate(day_plans):
            if day_plan.total_minutes == 0:
                continue
                
            allocated = sum(t.duration_minutes for t in day_plan.tasks)
            
            if allocated > constraints.minutes_per_day:
                # Find tasks to move
                overflow = allocated - constraints.minutes_per_day
                tasks_to_move = []
                
                # Sort tasks by duration (move smaller ones first)
                sorted_tasks = sorted(day_plan.tasks, key=lambda t: t.duration_minutes)
                
                for task in reversed(sorted_tasks):
                    if sum(t.duration_minutes for t in tasks_to_move) >= overflow:
                        break
                    tasks_to_move.append(task)
                
                # Find next available day
                for task in tasks_to_move:
                    for j in range(i + 1, len(day_plans)):
                        next_day = day_plans[j]
                        if next_day.total_minutes == 0:
                            continue
                        
                        next_allocated = sum(t.duration_minutes for t in next_day.tasks)
                        if next_allocated + task.duration_minutes <= constraints.minutes_per_day:
                            # Move task
                            day_plan.tasks.remove(task)
                            task.day = j + 1
                            next_day.tasks.append(task)
                            break
        
        return day_plans


# =============================================================================
# TOOL FUNCTIONS FOR AGENTS
# =============================================================================

# Global instances
_task_store = TaskStore()
_progress_tracker = ProgressTracker()
_calendar_allocator = CalendarAllocator()


def save_plan(plan_json: str) -> dict:
    """
    Save a week plan to storage.
    
    Args:
        plan_json: JSON string of the WeekPlan
        
    Returns:
        dict with plan_id and status
    """
    try:
        plan_data = json.loads(plan_json)
        plan = WeekPlan(**plan_data)
        plan_id = _task_store.save_plan(plan)
        _progress_tracker.init_progress(plan)
        return {"status": "success", "plan_id": plan_id}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def get_plan(plan_id: str) -> dict:
    """
    Retrieve a plan by ID.
    
    Args:
        plan_id: The plan ID
        
    Returns:
        dict with plan data or error
    """
    plan = _task_store.get_plan(plan_id)
    if plan:
        return {"status": "success", "plan": plan.model_dump()}
    return {"status": "error", "error": "Plan not found"}


def record_check_in(
    plan_id: str,
    day: int,
    status: str,
    tasks_done: str,
    notes: str = ""
) -> dict:
    """
    Record a daily check-in.
    
    Args:
        plan_id: The plan ID
        day: Day number (1-7)
        status: done, partial, or missed
        tasks_done: Comma-separated task IDs that were completed
        notes: Optional notes
        
    Returns:
        dict with updated progress
    """
    try:
        checkin = CheckIn(
            id=str(uuid.uuid4()),
            plan_id=plan_id,
            day=day,
            date=date.today(),
            status=CheckInStatus(status),
            tasks_completed=tasks_done.split(",") if tasks_done else [],
            notes=notes or None
        )
        progress = _progress_tracker.record_checkin(plan_id, checkin)
        return {
            "status": "success",
            "progress": _progress_tracker.get_stats(plan_id)
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def get_progress_stats(plan_id: str) -> dict:
    """
    Get progress statistics for a plan.
    
    Args:
        plan_id: The plan ID
        
    Returns:
        dict with progress stats
    """
    stats = _progress_tracker.get_stats(plan_id)
    if stats:
        return {"status": "success", **stats}
    return {"status": "error", "error": "No progress found"}


def allocate_schedule(
    tasks_json: str,
    minutes_per_day: int,
    active_days: str
) -> dict:
    """
    Allocate tasks to a 7-day schedule.
    
    Args:
        tasks_json: JSON array of tasks
        minutes_per_day: Daily time budget
        active_days: Comma-separated day numbers (1=Monday)
        
    Returns:
        dict with schedule and any warnings
    """
    try:
        tasks_data = json.loads(tasks_json)
        tasks = [Task(**t) for t in tasks_data]
        
        constraints = UserConstraints(
            minutes_per_day=minutes_per_day,
            active_days=[int(d) for d in active_days.split(",")]
        )
        
        day_plans = _calendar_allocator.allocate(tasks, constraints)
        is_valid, issues = _calendar_allocator.validate_allocation(day_plans, constraints)
        
        if not is_valid:
            day_plans = _calendar_allocator.rebalance(day_plans, constraints)
            _, remaining_issues = _calendar_allocator.validate_allocation(day_plans, constraints)
            issues = remaining_issues
        
        return {
            "status": "success",
            "schedule": [dp.model_dump() for dp in day_plans],
            "is_valid": len(issues) == 0,
            "warnings": issues
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def generate_plan_id() -> dict:
    """Generate a unique plan ID."""
    return {"plan_id": str(uuid.uuid4())}
