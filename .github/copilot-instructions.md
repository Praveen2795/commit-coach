NOTE: Please use google ADK as agent framework. And use Opik for observability. Below are the resouces u can reference.
Link to ADK: https://github.com/google/adk-samples/tree/main/python
Link to Opik: https://github.com/comet-ml/opik


CommitCoach idea
“CommitCoach: The Anti-Rabbit-Hole Execution Agent for busy knowledge workers”

A multi-agent coach that turns a vague goal into a 7-day execution plan in under 90 seconds, then adapts daily—without endless questioning.

The core user problem

Most “goal planners” fail because they:

ask too many questions (rabbit hole)

create unrealistic schedules

don’t handle “I slipped” moments

don’t measure plan quality

CommitCoach fixes this with hard rules + eval-driven planning.

The key differentiator (what makes it win)
The Anti-Rabbit-Hole Contract

CommitCoach is governed by a policy:

Ask max 3 clarifying questions

If user doesn’t answer, proceed with smart defaults

Output must always include:

1-week plan

daily time budget

milestones + success metric

“If I miss a day” recovery rule

This is extremely demo-friendly and measurable.

Agent architecture (simple, but real)
Agents

Intake Agent

extracts goal + constraints quickly

asks at most 3 questions (time/day, days/week, priority)

Plan Agent

decomposes goal into milestones → tasks

Scheduler Agent

allocates tasks into a 7-day plan given constraints

Critic Agent

checks feasibility + over-ambition + vagueness

returns “fix suggestions” to Planner/Scheduler

Coach Agent

writes the final message + check-in plan

handles “I slipped” recovery

Tools

simple “calendar” allocator (even mocked)

task store (SQLite / JSON)

progress tracker (streak + completion)

What the product looks like (MVP UI)

Streamlit / web app with 3 screens:

Screen 1: Plan Creation

Inputs:

Goal text

Time/day slider

Days/week

Deadline (optional)
Output:

Week plan (Mon–Sun)

“Minimum viable day” (MVD)

success metric (measurable)

Screen 2: Daily Check-in (30 seconds)

User selects:

✅ done / ⚠️ partial / ❌ missed
Agent responds:

adjust tomorrow plan

recovery strategy

1 motivational line (not cheesy)

Screen 3: Dashboard

streak

completion %

confidence score (self-reported)

next milestone

Demo scenario (perfect for judges)

User says:

“I want to stop procrastinating and publish 1 technical blog per week. I have 45 minutes on weekdays.”

CommitCoach asks max 3 questions, then produces:

a 7-day schedule

a template workflow (outline → draft → edit → publish)

“If you miss a day, do the Minimum Viable Day: outline only (15 min).”

Then you do a check-in:

“I missed Tuesday.”

Coach adapts the plan and compresses tasks without guilt.

How Opik becomes the hero (built into the idea)

This project is basically an “agent quality” showcase, so Opik fits naturally:

What you log (traces)

each agent step (intake → plan → schedule → critique → revise)

number of clarifying questions

constraint extraction

schedule allocation decisions

Dataset (50 test goals)

Mix of:

vague goals

time-constrained goals

failure/restart goals

over-ambitious goals

“multiple goals at once” goals

Evals (score every run)

Rabbit-hole score

must draft a plan within ≤3 questions

Feasibility score

daily minutes allocated ≤ user budget

Actionability score

tasks must include verbs + measurable outcome

Constraint adherence

respects user time/day, days/week, deadline

Recovery quality

provides MVD + restart strategy

Optimizer story (what you’ll say)

“We used Opik’s evaluations on a fixed dataset to find our top failure mode (over-questioning). Then we used Opik Optimizer to tune the planner prompt and improved our rabbit-hole score from X to Y.”

What makes it “non-trivial”

Two things:

Critic loop (planner/scheduler revise based on critic)

Recovery loop (missed day triggers adaptation)

These two loops create real “agentic” behavior.