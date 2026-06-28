import streamlit as st
from agent import ask_agent
from datetime import date

st.set_page_config(page_title="PriorAI", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    .stApp { font-family: 'Segoe UI', sans-serif; }
    .metric-card {
        background: white;
        padding: 12px 16px;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        margin-bottom: 8px;
    }
    .metric-number { font-size: 26px; font-weight: 700; color: #6c63ff; }
    .metric-label { font-size: 11px; color: #888; margin-top: 2px; }
    .header-bar {
        background: linear-gradient(135deg, #6c63ff, #a78bfa);
        padding: 20px 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 20px;
    }
    .header-bar h1 { color: white; margin: 0; font-size: 30px; }
    .header-bar p { color: rgba(255,255,255,0.85); margin: 4px 0 0 0; font-size: 13px; }
    .nudge-box {
        background: #fff7ed;
        border-left: 4px solid #f97316;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 10px;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# ── Initialize session state ──
if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "👋 Hi! I'm **PriorAI**. Add your tasks in the sidebar, then chat with me to prioritize and plan them. What's on your plate today?"
    }]

# ── SIDEBAR ──
with st.sidebar:
    st.markdown("## 📋 Task Tracker")
    st.divider()

    # Stats
    tasks = st.session_state.tasks
    total = len(tasks)
    done_count = sum(1 for t in tasks if t["done"])
    pending_count = total - done_count
    high_count = sum(1 for t in tasks if "High" in t["urgency"] and not t["done"])

    if total > 0:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="metric-card"><div class="metric-number">{total}</div><div class="metric-label">Total</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><div class="metric-number" style="color:#10b981">{done_count}</div><div class="metric-label">Done</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><div class="metric-number" style="color:#ef4444">{high_count}</div><div class="metric-label">Urgent</div></div>', unsafe_allow_html=True)
        st.progress(done_count / total, text=f"{int(done_count/total*100)}% Complete")
        st.divider()

    # Proactive nudges
    overdue = [t for t in tasks if not t["done"] and (date.today() - date.fromisoformat(t["deadline"])).days > 0]
    due_today = [t for t in tasks if not t["done"] and date.fromisoformat(t["deadline"]) == date.today()]

    if overdue:
        for t in overdue:
            st.markdown(f'<div class="nudge-box">🚨 <b>{t["name"]}</b> is overdue! Take action now.</div>', unsafe_allow_html=True)
    if due_today:
        for t in due_today:
            st.markdown(f'<div class="nudge-box">⚠️ <b>{t["name"]}</b> is due today!</div>', unsafe_allow_html=True)

    # Add task form
    with st.form("add_task_form", clear_on_submit=True):
        st.markdown("**➕ Add New Task**")
        task_name = st.text_input("Task Name", placeholder="e.g. Submit report")
        deadline = st.date_input("Deadline", min_value=date.today())
        urgency = st.selectbox("Urgency", ["🔴 High", "🟡 Medium", "🟢 Low"])
        submitted = st.form_submit_button("Add Task", use_container_width=True)
        if submitted and task_name:
            st.session_state.tasks.append({
                "name": task_name,
                "deadline": str(deadline),
                "urgency": urgency,
                "done": False
            })
            st.success("✅ Task added!")
            st.rerun()

    st.divider()

    # Task list with countdown
    if st.session_state.tasks:
        st.markdown("**Your Tasks**")
        for i, task in enumerate(st.session_state.tasks):
            task_date = date.fromisoformat(task["deadline"])
            days_left = (task_date - date.today()).days
            if days_left < 0:
                countdown = "🚨 Overdue!"
            elif days_left == 0:
                countdown = "⚠️ Due Today!"
            elif days_left == 1:
                countdown = "⏰ Due Tomorrow!"
            else:
                countdown = f"🗓 {days_left} days left"

            col1, col2 = st.columns([5, 1])
            with col1:
                done = st.checkbox(
                    f"{task['urgency']} **{task['name']}**  \n{countdown} · {task['deadline']}",
                    value=task["done"],
                    key=f"task_{i}"
                )
                st.session_state.tasks[i]["done"] = done
            with col2:
                if st.button("🗑", key=f"del_{i}"):
                    st.session_state.tasks.pop(i)
                    st.rerun()
    else:
        st.info("No tasks yet. Add one above!")

# ── MAIN AREA ──
st.markdown("""
<div class="header-bar">
    <h1>🧠 PriorAI</h1>
    <p>Your AI-powered productivity companion — prioritize smarter, not harder.</p>
</div>
""", unsafe_allow_html=True)

# Action buttons row
pending_tasks = [t for t in st.session_state.tasks if not t["done"]]

col1, col2 = st.columns([2, 8])
with col1:
    if pending_tasks:
        if st.button("⚡ Generate Daily Plan", type="primary", use_container_width=True):
            task_list = "\n".join([
                f"- {t['name']} (Deadline: {t['deadline']}, Urgency: {t['urgency']})"
                for t in pending_tasks
            ])
            auto_prompt = f"Here are my pending tasks:\n{task_list}\n\nCreate a prioritized daily plan with time blocks."
            st.session_state.messages.append({"role": "user", "content": auto_prompt})
            with st.chat_message("user"):
                st.markdown(auto_prompt)
            with st.chat_message("assistant"):
                with st.spinner("Building your plan..."):
                    try:
                        response = ask_agent(auto_prompt)
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception:
                        st.error("⚠️ API quota exceeded. Try again tomorrow.")

with col2:
    if pending_tasks:
        if st.button("🔍 Break Down My Tasks", use_container_width=False):
            task_list = "\n".join([f"- {t['name']}" for t in pending_tasks])
            auto_prompt = f"Break down each of these tasks into 3-5 actionable subtasks:\n{task_list}"
            st.session_state.messages.append({"role": "user", "content": auto_prompt})
            with st.chat_message("user"):
                st.markdown(auto_prompt)
            with st.chat_message("assistant"):
                with st.spinner("Breaking down tasks..."):
                    try:
                        response = ask_agent(auto_prompt)
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception:
                        st.error("⚠️ API quota exceeded. Try again tomorrow.")

st.divider()

# Chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything about your tasks..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = ask_agent(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception:
                st.error("⚠️ API quota exceeded. Try again tomorrow.")