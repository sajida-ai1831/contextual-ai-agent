import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

memory = []
pending_task = None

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

    items = [w for w in words if w and w not in stop_words and len(w) > 2]

    return items

# -------- TASK --------
def clean_task(text):
    if "shopping" in text:
        return "shopping list"
    if "Medicine" in text:
        return "Medicine"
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
    global pending_task

    if not pending_task:
        return None

    day = extract_day(text)
    time = extract_time(text)

    if day:
        pending_task["day"] = day

    if time:
        pending_task["time"] = time

    if pending_task.get("day") and pending_task.get("time"):
        result = complete_task(pending_task)
        pending_task = None
        return result

    if not pending_task.get("day"):
        return "Which day should I save this for?"

    if not pending_task.get("time"):
        return "What time should I save this?"

# -------- SAVE --------
def save_task(text):
    global pending_task

    task = clean_task(text)
    items = extract_items(text)
    day = extract_day(text)
    time = extract_time(text)

    pending_task = {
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

    msg = "Here are your tasks:\n"
    for i, t in enumerate(memory, 1):
        line = f"{i}. {t['task']} → {t['day']} {t['time']}"
        if t["items"]:
            line += f" | Items: {', '.join(t['items'])}"
        msg += line + "\n"

    return msg

# -------- DELETE --------
def delete_task(text):
    global memory

    numbers = re.findall(r'\d+', text)
    if numbers:
        idx = int(numbers[0]) - 1
        if 0 <= idx < len(memory):
            removed = memory.pop(idx)
            return f"Deleted ✅ {removed['task']}"
        else:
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

# -------- MAIN --------
print("🤖 Smart Assistant (Final Version)\nType 'exit' to stop\n")

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    text = normalize_text(user_input)
    words = text.split()

    # -------- CONTEXT --------
    follow = handle_pending(text)
    if follow:
        print("Agent:", follow)
        continue

    result = None

    # -------- TIMEZONE --------
    result = get_country_time(text)
    if result:
        print("Agent:", result)
        continue

    # -------- SAVE --------
    if any(w in words for w in ["save","add","set","remind"]):
        result = save_task(text)

    # -------- DELETE --------
    elif any(w in words for w in ["delete","remove"]):
        result = delete_task(text)

    # -------- SHOW --------
    elif any(w in words for w in ["show","list","recall"]):
        result = show_tasks()

    # -------- GREETING --------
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

    print("Agent:", result)