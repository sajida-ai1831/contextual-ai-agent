import streamlit as st
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

# -------- SESSION STATE --------
if "memory" not in st.session_state:
    st.session_state.memory = []

if "pending_task" not in st.session_state:
    st.session_state.pending_task = None

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi 😊 How can I help you?"}
    ]

memory = st.session_state.memory

# -------- NORMALIZE --------
def normalize_text(text):
    return text.lower().strip()

# -------- DAY --------
def extract_day(text):
    today = datetime.now()

    if "today" in text:
        return today.strftime("%A")

    if "tomorrow" in text:
        return (today + timedelta(days=1)).strftime("%A")

    days = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
    for d in days:
        if d in text:
            return d.capitalize()

    return None

# -------- TIME --------
def extract_time(text):
    match = re.search(r'\b\d{1,2}(am|pm)\b', text)
    return match.group() if match else None

# -------- ITEMS --------
def extract_items(text):
    text = text.lower()

    text = re.sub(r"(save|add|set|remind|shopping list|its|it's|it is|for|tomorrow|today|at)", "", text)

    words = re.split(r'[,\s]+', text)

    stop_words = {
        "can","you","please","me","my","i","need","to","go",
        "want","list","shopping","is","are","the","a","and"
    }

    return [w for w in words if w and w not in stop_words and len(w) > 2]

# -------- TASK --------
def clean_task(text):
    if "shopping" in text:
        return "shopping list"
    if "meeting" in text:
        return "meeting"
    if "walk" in text:
        return "walk"
    return "task"

# -------- COMPLETE SAVE --------
def complete_task(task):
    memory.append(task)
    return f"Saved ✅ {task['task']} ({task['day']} {task['time']})"

# -------- HANDLE CONTEXT --------
def handle_pending(text):
    pending = st.session_state.pending_task
    if not pending:
        return None

    day = extract_day(text)
    time = extract_time(text)

    if day:
        pending["day"] = day

    if time:
        pending["time"] = time

    if pending.get("day") and pending.get("time"):
        result = complete_task(pending)
        st.session_state.pending_task = None
        return result

    if not pending.get("day"):
        return "Which day should I save this for?"

    if not pending.get("time"):
        return "What time should I save this?"

# -------- SAVE --------
def save_task(text):
    task = clean_task(text)
    items = extract_items(text)
    day = extract_day(text)
    time = extract_time(text)

    st.session_state.pending_task = {
        "task": task,
        "items": items,
        "day": day,
        "time": time
    }

    return handle_pending("")

# -------- SHOW --------
def show_tasks():
    if not memory:
        return "No tasks saved yet."

    msg = ""
    for i, t in enumerate(memory, 1):
        line = f"{i}. {t['task']} → {t['day']} {t['time']}"
        if t["items"]:
            line += f" | Items: {', '.join(t['items'])}"
        msg += line + "\n"

    return msg

# -------- DELETE --------
def delete_task(text):
    numbers = re.findall(r'\d+', text)

    if numbers:
        idx = int(numbers[0]) - 1
        if 0 <= idx < len(memory):
            removed = memory.pop(idx)
            return f"Deleted ✅ {removed['task']}"
        return "Invalid task number."

    for i, t in enumerate(memory):
        if t["task"] in text:
            removed = memory.pop(i)
            return f"Deleted ✅ {removed['task']}"

    return "Couldn't find that task."

# -------- TIMEZONE --------
def get_country_time(text):
    zones = {
        "india": "Asia/Kolkata",
        "usa": "America/New_York",
        "uk": "Europe/London",
        "dubai": "Asia/Dubai"
    }

    for c in zones:
        if c in text:
            now = datetime.now(ZoneInfo(zones[c]))
            return f"Current time in {c.capitalize()} is {now.strftime('%I:%M %p')}"

# -------- UI --------
st.title("🤖 Smart AI Assistant")

# Show chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
user_input = st.chat_input("Type your message...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    text = normalize_text(user_input)
    words = text.split()

    # -------- CONTEXT --------
    result = handle_pending(text)

    if not result:
        result = get_country_time(text)

    if not result:
        if any(w in words for w in ["save","add","set","remind"]):
            result = save_task(text)

        elif any(w in words for w in ["delete","remove"]):
            result = delete_task(text)

        elif any(w in words for w in ["show","list","recall"]):
            result = show_tasks()

        elif any(g in text for g in ["hi","hello","hey"]):
            if "how" in text:
                result = "Hi 😊 I'm doing well! How about you?"
            else:
                result = "Hi 😊 How can I help you?"

        elif any(h in text for h in ["how are you","how ru","how r u"]):
            result = "I'm doing well 😊 How about you?"

        elif "good" in text:
            result = "Nice to hear that 😊"

        elif "thank" in text:
            result = "You're welcome 😊"

        elif "time" in text:
            result = f"Current time is {datetime.now().strftime('%I:%M %p')}"

        elif "date" in text or "day" in text:
            result = f"Today is {datetime.now().strftime('%A, %d %B %Y')}"

        else:
            result = "Could you please tell me more clearly?"

    st.session_state.messages.append({"role": "assistant", "content": result})

    with st.chat_message("assistant"):
        st.markdown(result)