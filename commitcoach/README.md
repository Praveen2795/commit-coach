# CommitCoach 🎯

**The Anti-Rabbit-Hole Execution Agent for busy knowledge workers**

A multi-agent coach that turns a vague goal into a 7-day execution plan in under 90 seconds, then adapts daily—without endless questioning.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      COMMITCOACH AGENT                          │
│              (Coordinator with Anti-Rabbit-Hole Rules)           │
└─────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌───────────────┐   ┌─────────────────┐   ┌───────────────┐
│ Intake Agent  │   │   Plan Agent    │   │Scheduler Agent│
│ (≤3 questions)│   │ (Milestones +   │   │ (7-day alloc) │
│               │   │  Tasks)         │   │               │
└───────────────┘   └─────────────────┘   └───────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Critic Agent   │
                    │ (Feasibility +  │
                    │  Quality Check) │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  Coach Agent    │
                    │ (Presentation + │
                    │  Check-ins)     │
                    └─────────────────┘
```

## 📋 The Anti-Rabbit-Hole Contract

CommitCoach is governed by a strict policy:

1. ✅ **Max 3 clarifying questions** - Never more, proceed with defaults if needed
2. ✅ **Always produce a plan** - Use smart defaults, never stall
3. ✅ **Complete output** including:
   - 7-day plan with daily tasks
   - Time budget per day
   - Milestones + success metrics
   - **MVD** (Minimum Viable Day) for bad days
   - Recovery rule for getting back on track

## 🚀 Quick Start

### 1. Prerequisites

```bash
# Already set up if you ran the research-assistant examples
cd /Users/praveen/Projects/learning/comet-opik-learning
source .venv/bin/activate
```

### 2. Run the Plan Creation Demo

```bash
python -m commitcoach.demo_plan
```

This shows:
- Goal intake with constraint extraction
- 7-day plan generation
- Evaluation scores (rabbit-hole, feasibility, actionability, etc.)

### 3. Run the Check-in Demo

```bash
python -m commitcoach.demo_checkin
```

This shows:
- Multi-turn conversation
- Handling done/partial/missed status
- Recovery and plan adjustment

### 4. Run Full Evaluation

```bash
python -m commitcoach.run_evaluation
```

This runs CommitCoach against the 50-goal test dataset and logs everything to Opik.

## 📊 Opik Metrics

CommitCoach logs the following to Opik for observability:

### Traces
- Each planning session
- Each check-in conversation
- Agent decisions and reasoning

### Evaluation Metrics

| Metric | Description |
|--------|-------------|
| **Rabbit-Hole Score** | ≤3 questions asked |
| **Feasibility Score** | Daily minutes ≤ user budget |
| **Actionability Score** | Tasks have verbs + outcomes |
| **Constraint Adherence** | Respects time/days/deadline |
| **Recovery Quality** | MVD + restart strategy included |
| **Plan Completeness** | All components present |

## 📁 Project Structure

```
commitcoach/
├── __init__.py          # Package init
├── config.py            # Configuration settings
├── models.py            # Pydantic data models
├── prompts.py           # Agent prompts
├── agents.py            # ADK agent definitions
├── tools.py             # Task store, calendar, progress tracker
├── dataset.py           # 50 test goals
├── evaluations.py       # Opik evaluation metrics
├── demo_plan.py         # Plan creation demo
├── demo_checkin.py      # Check-in demo
├── run_evaluation.py    # Full evaluation runner
└── data/                # JSON storage for tasks/progress
```

## 🧪 Test Dataset (50 Goals)

The test dataset covers:

| Category | Count | Purpose |
|----------|-------|---------|
| **Vague** | 10 | Test goal clarification |
| **Time-Constrained** | 10 | Test scheduling under pressure |
| **Over-Ambitious** | 10 | Test ambition detection |
| **Restart/Recovery** | 10 | Test failure recovery handling |
| **Clear/Specific** | 10 | Test plan quality for good inputs |

## 🎯 Demo Scenario

**User says:**
> "I want to stop procrastinating and publish 1 technical blog per week. I have 45 minutes on weekdays."

**CommitCoach produces:**
- 7-day schedule (Mon-Fri active, Sat-Sun buffer)
- Template workflow: Outline → Draft → Edit → Publish
- MVD: "If you miss a day, do outline only (15 min)"

**Day 3 Check-in:**
> "I missed Tuesday."

**CommitCoach responds:**
- No guilt messaging
- Adapts plan and compresses tasks
- Provides recovery path

## 📈 View in Opik

After running demos, check your Opik dashboard:

```
https://www.comet.com/opik
Project: commitcoach
```

You'll see:
- Trace hierarchy for each session
- Token usage and latency
- Evaluation scores per goal
- Comparison across goal categories
