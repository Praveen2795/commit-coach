#!/usr/bin/env python3
"""
CommitCoach Streamlit UI

3-screen app for goal planning and tracking:
1. Plan Creation - Set your goal and get a 7-day plan
2. Daily Check-in - Report progress and get coaching
3. Dashboard - View streaks, progress, and stats
"""

import asyncio
import os
import sys
import json
from datetime import date, datetime

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# Check API keys
if not os.getenv("GOOGLE_API_KEY"):
    st.error("❌ Please set GOOGLE_API_KEY in your .env file")
    st.stop()

# Suppress warnings
os.environ["ADK_SUPPRESS_GEMINI_LITELLM_WARNINGS"] = "true"

from commitcoach.agents import create_traced_commitcoach
from commitcoach.evaluations import evaluate_response

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================

def init_session_state():
    """Initialize all session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "current_plan" not in st.session_state:
        st.session_state.current_plan = None
    if "plan_response" not in st.session_state:
        st.session_state.plan_response = None
    if "check_ins" not in st.session_state:
        st.session_state.check_ins = []
    if "streak" not in st.session_state:
        st.session_state.streak = 0
    if "current_day" not in st.session_state:
        st.session_state.current_day = 1
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "tracer" not in st.session_state:
        st.session_state.tracer = None
    if "runner" not in st.session_state:
        st.session_state.runner = None
    if "session_service" not in st.session_state:
        st.session_state.session_service = None
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "eval_scores" not in st.session_state:
        st.session_state.eval_scores = None


def get_or_create_agent():
    """Get or create the CommitCoach agent."""
    if st.session_state.agent is None:
        with st.spinner("🚀 Initializing CommitCoach..."):
            agent, tracer = create_traced_commitcoach()
            session_service = InMemorySessionService()
            runner = Runner(
                agent=agent,
                app_name="commitcoach-ui",
                session_service=session_service,
            )
            
            # Create session synchronously
            loop = asyncio.new_event_loop()
            session = loop.run_until_complete(
                session_service.create_session(
                    app_name="commitcoach-ui",
                    user_id="streamlit-user",
                )
            )
            loop.close()
            
            st.session_state.agent = agent
            st.session_state.tracer = tracer
            st.session_state.runner = runner
            st.session_state.session_service = session_service
            st.session_state.session_id = session.id
    
    return (
        st.session_state.agent,
        st.session_state.tracer,
        st.session_state.runner,
        st.session_state.session_service,
        st.session_state.session_id,
    )


async def send_message_async(runner, session_id, message: str) -> str:
    """Send a message to CommitCoach and get response."""
    user_content = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=message)]
    )
    
    response = ""
    async for event in runner.run_async(
        user_id="streamlit-user",
        session_id=session_id,
        new_message=user_content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, 'text') and part.text:
                    response += part.text
    
    return response


def send_message(message: str) -> str:
    """Synchronous wrapper for sending messages."""
    _, tracer, runner, _, session_id = get_or_create_agent()
    
    loop = asyncio.new_event_loop()
    response = loop.run_until_complete(
        send_message_async(runner, session_id, message)
    )
    loop.close()
    
    # Flush traces
    tracer.flush()
    
    return response


# =============================================================================
# PAGE 1: PLAN CREATION
# =============================================================================

def render_plan_creation():
    """Render the plan creation screen."""
    st.header("📋 Create Your 7-Day Plan")
    
    st.markdown("""
    Tell CommitCoach your goal and constraints. You'll get a complete 7-day plan
    with daily tasks, milestones, and a recovery strategy.
    
    **CommitCoach will ask max 3 questions** - then deliver your plan!
    """)
    
    # Goal input
    col1, col2 = st.columns([3, 1])
    
    with col1:
        goal = st.text_area(
            "🎯 What's your goal?",
            placeholder="e.g., I want to publish 1 technical blog post per week. I have 45 minutes on weekdays.",
            height=100,
        )
    
    with col2:
        st.markdown("**Quick presets:**")
        if st.button("📝 Blog writing"):
            goal = "I want to publish 1 technical blog post per week. I have 45 minutes on weekdays."
        if st.button("📚 Learn coding"):
            goal = "I want to learn Python basics. I have 30 minutes on weekdays."
        if st.button("🏃 Start running"):
            goal = "I want to start running and build up to 5K. I have 30 minutes, 4 days a week."
    
    # Constraints (optional)
    with st.expander("⚙️ Optional: Set your constraints"):
        col1, col2, col3 = st.columns(3)
        with col1:
            minutes = st.slider("Minutes per day", 10, 120, 30, 5)
        with col2:
            days = st.multiselect(
                "Active days",
                ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                default=["Mon", "Tue", "Wed", "Thu", "Fri"]
            )
        with col3:
            deadline = st.date_input("Deadline (optional)", value=None)
    
    # Generate plan button
    if st.button("🚀 Generate My Plan", type="primary", disabled=not goal):
        with st.spinner("🤔 CommitCoach is creating your personalized plan..."):
            # Build the full prompt with constraints
            full_prompt = goal
            if minutes != 30 or len(days) != 5:
                full_prompt += f"\n\nConstraints: {minutes} minutes per day, on {', '.join(days)}."
            if deadline:
                full_prompt += f" Deadline: {deadline}."
            
            response = send_message(full_prompt)
            st.session_state.plan_response = response
            st.session_state.current_plan = {
                "goal": goal,
                "minutes": minutes,
                "days": days,
                "created_at": datetime.now().isoformat(),
            }
            
            # Evaluate the response
            st.session_state.eval_scores = evaluate_response(response, minutes_per_day=minutes)
    
    # Display plan if generated
    if st.session_state.plan_response:
        st.markdown("---")
        st.subheader("📅 Your 7-Day Plan")
        st.markdown(st.session_state.plan_response)
        
        # Show evaluation scores
        if st.session_state.eval_scores:
            st.markdown("---")
            st.subheader("📊 Plan Quality Scores")
            
            cols = st.columns(3)
            scores = st.session_state.eval_scores
            
            metrics = [
                ("rabbit_hole_score", "🐰 Anti-Rabbit-Hole"),
                ("feasibility_score", "✅ Feasibility"),
                ("actionability_score", "🎯 Actionability"),
                ("constraint_adherence_score", "📏 Constraints"),
                ("recovery_quality_score", "🛟 Recovery"),
                ("plan_completeness_score", "📋 Completeness"),
            ]
            
            for i, (key, label) in enumerate(metrics):
                with cols[i % 3]:
                    score = scores[key]["score"]
                    color = "green" if score >= 0.7 else "orange" if score >= 0.4 else "red"
                    st.metric(label, f"{score:.0%}")
            
            st.metric("📈 Overall Score", f"{scores['overall_score']:.0%}")
        
        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Accept Plan & Start"):
                st.session_state.current_day = 1
                st.session_state.streak = 0
                st.session_state.check_ins = []
                st.success("Plan accepted! Head to Daily Check-in to start tracking.")
        with col2:
            if st.button("🔄 Generate New Plan"):
                st.session_state.plan_response = None
                st.session_state.eval_scores = None
                st.rerun()


# =============================================================================
# PAGE 2: DAILY CHECK-IN
# =============================================================================

def render_daily_checkin():
    """Render the daily check-in screen."""
    st.header("📝 Daily Check-in")
    
    if not st.session_state.plan_response:
        st.warning("⚠️ No active plan. Please create a plan first!")
        if st.button("Go to Plan Creation"):
            st.session_state.page = "plan"
            st.rerun()
        return
    
    # Current day info
    st.markdown(f"### Day {st.session_state.current_day} of 7")
    st.progress(st.session_state.current_day / 7)
    
    # Streak display
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🔥 Current Streak", f"{st.session_state.streak} days")
    with col2:
        completed = len([c for c in st.session_state.check_ins if c["status"] == "done"])
        st.metric("✅ Days Completed", f"{completed}/7")
    with col3:
        st.metric("📅 Today", date.today().strftime("%A"))
    
    st.markdown("---")
    
    # Check-in form
    st.subheader("How did today go?")
    
    status = st.radio(
        "Select your status:",
        ["✅ Done - Completed today's tasks",
         "⚠️ Partial - Did some but not all",
         "❌ Missed - Couldn't do it today"],
        horizontal=True,
    )
    
    notes = st.text_input("Any notes? (optional)", placeholder="e.g., Work emergency came up")
    
    # Confidence slider
    confidence = st.slider(
        "How confident are you about tomorrow?",
        1, 10, 5,
        help="1 = Not confident, 10 = Very confident"
    )
    
    if st.button("📤 Submit Check-in", type="primary"):
        # Determine status string
        if "Done" in status:
            status_str = "done"
            st.session_state.streak += 1
        elif "Partial" in status:
            status_str = "partial"
            # Partial keeps streak
        else:
            status_str = "missed"
            st.session_state.streak = 0
        
        # Build check-in message
        checkin_msg = f"Day {st.session_state.current_day} check-in: "
        if status_str == "done":
            checkin_msg += "I completed today's tasks! ✅"
        elif status_str == "partial":
            checkin_msg += f"I partially completed today - {notes or 'did some work'}. ⚠️"
        else:
            checkin_msg += f"I missed today. {notes or 'Couldnt make it'}. ❌"
        
        checkin_msg += f" Confidence for tomorrow: {confidence}/10."
        
        with st.spinner("🤔 CommitCoach is responding..."):
            response = send_message(checkin_msg)
        
        # Save check-in
        st.session_state.check_ins.append({
            "day": st.session_state.current_day,
            "status": status_str,
            "notes": notes,
            "confidence": confidence,
            "response": response,
            "timestamp": datetime.now().isoformat(),
        })
        
        # Show response
        st.markdown("---")
        st.subheader("🤖 CommitCoach says:")
        st.markdown(response)
        
        # Next day button
        if st.session_state.current_day < 7:
            if st.button("➡️ Move to Next Day"):
                st.session_state.current_day += 1
                st.rerun()
        else:
            st.success("🎉 Week complete! Check your Dashboard for the summary.")
    
    # Show recent check-ins
    if st.session_state.check_ins:
        st.markdown("---")
        st.subheader("📜 Recent Check-ins")
        for checkin in reversed(st.session_state.check_ins[-3:]):
            status_emoji = {"done": "✅", "partial": "⚠️", "missed": "❌"}[checkin["status"]]
            st.markdown(f"**Day {checkin['day']}** {status_emoji} - {checkin.get('notes', 'No notes')}")


# =============================================================================
# PAGE 3: DASHBOARD
# =============================================================================

def render_dashboard():
    """Render the dashboard screen."""
    st.header("📊 Dashboard")
    
    if not st.session_state.plan_response:
        st.warning("⚠️ No active plan. Please create a plan first!")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_checkins = len(st.session_state.check_ins)
    completed = len([c for c in st.session_state.check_ins if c["status"] == "done"])
    partial = len([c for c in st.session_state.check_ins if c["status"] == "partial"])
    missed = len([c for c in st.session_state.check_ins if c["status"] == "missed"])
    
    with col1:
        st.metric("🔥 Current Streak", f"{st.session_state.streak} days")
    with col2:
        completion = (completed + partial * 0.5) / 7 * 100 if total_checkins > 0 else 0
        st.metric("📈 Completion", f"{completion:.0f}%")
    with col3:
        avg_confidence = sum(c.get("confidence", 5) for c in st.session_state.check_ins) / max(total_checkins, 1)
        st.metric("💪 Avg Confidence", f"{avg_confidence:.1f}/10")
    with col4:
        st.metric("📅 Current Day", f"{st.session_state.current_day}/7")
    
    # Progress visualization
    st.markdown("---")
    st.subheader("📅 Week Overview")
    
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cols = st.columns(7)
    
    for i, (col, day) in enumerate(zip(cols, days)):
        with col:
            day_num = i + 1
            checkin = next((c for c in st.session_state.check_ins if c["day"] == day_num), None)
            
            if checkin:
                status_emoji = {"done": "✅", "partial": "⚠️", "missed": "❌"}[checkin["status"]]
                st.markdown(f"**{day}**")
                st.markdown(f"<h2 style='text-align: center;'>{status_emoji}</h2>", unsafe_allow_html=True)
            elif day_num == st.session_state.current_day:
                st.markdown(f"**{day}**")
                st.markdown("<h2 style='text-align: center;'>📍</h2>", unsafe_allow_html=True)
            else:
                st.markdown(f"**{day}**")
                st.markdown("<h2 style='text-align: center;'>⬜</h2>", unsafe_allow_html=True)
    
    # Stats breakdown
    st.markdown("---")
    st.subheader("📊 Stats Breakdown")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Check-in Status Distribution**")
        if total_checkins > 0:
            st.progress(completed / 7, text=f"✅ Done: {completed}")
            st.progress(partial / 7, text=f"⚠️ Partial: {partial}")
            st.progress(missed / 7, text=f"❌ Missed: {missed}")
        else:
            st.info("No check-ins yet")
    
    with col2:
        st.markdown("**Goal Summary**")
        if st.session_state.current_plan:
            st.markdown(f"🎯 **Goal:** {st.session_state.current_plan['goal'][:100]}...")
            st.markdown(f"⏱️ **Time budget:** {st.session_state.current_plan['minutes']} min/day")
            st.markdown(f"📅 **Active days:** {', '.join(st.session_state.current_plan['days'])}")
    
    # Check-in history
    if st.session_state.check_ins:
        st.markdown("---")
        st.subheader("📜 Check-in History")
        
        for checkin in reversed(st.session_state.check_ins):
            status_emoji = {"done": "✅", "partial": "⚠️", "missed": "❌"}[checkin["status"]]
            with st.expander(f"Day {checkin['day']} - {status_emoji} {checkin['status'].title()}"):
                st.markdown(f"**Notes:** {checkin.get('notes', 'None')}")
                st.markdown(f"**Confidence:** {checkin.get('confidence', 'N/A')}/10")
                st.markdown("**Coach Response:**")
                st.markdown(checkin.get("response", "N/A"))
    
    # Opik link
    st.markdown("---")
    st.info("📊 **View detailed traces in Opik:** [Open Opik Dashboard](https://www.comet.com/opik)")


# =============================================================================
# MAIN APP
# =============================================================================

def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="CommitCoach",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    
    # Initialize session state
    init_session_state()
    
    # Sidebar navigation
    st.sidebar.title("🎯 CommitCoach")
    st.sidebar.markdown("*The Anti-Rabbit-Hole Goal Coach*")
    st.sidebar.markdown("---")
    
    page = st.sidebar.radio(
        "Navigate",
        ["📋 Plan Creation", "📝 Daily Check-in", "📊 Dashboard"],
        label_visibility="collapsed",
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Quick Stats")
    st.sidebar.metric("Streak", f"🔥 {st.session_state.streak}")
    st.sidebar.metric("Day", f"📅 {st.session_state.current_day}/7")
    
    if st.sidebar.button("🔄 Reset Everything"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("*Powered by Google ADK + Opik*")
    
    # Render selected page
    if "Plan" in page:
        render_plan_creation()
    elif "Check-in" in page:
        render_daily_checkin()
    else:
        render_dashboard()


if __name__ == "__main__":
    main()
