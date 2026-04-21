#  🤖 Smart AI Assistant (Agent)
A lightweight AI-powered assistant built using **Python, Streamlit, and Ollama**, capable of managing tasks and interacting naturally like a human.

---

##  Features

-  Natural conversation with AI
-  Save tasks (walk, meeting, movie, medicine, etc.)
-  View saved tasks
-  Delete tasks (by number or name)
-  Understand time (e.g., 5pm, 9am)
-  Understand day (today, tomorrow, weekdays)
-  Hybrid logic (rule-based + AI)

---

##  Architecture

This project follows a **hybrid AI design**:

### Rule-Based Logic (Python)
Handles:
- Saving tasks
- Showing tasks
- Deleting tasks
- Date & time queries

###  AI Model (Ollama - tinyllama)
Handles:
- General conversation
- User queries

This approach avoids hallucination and improves reliability.

---

## Tech Stack

- Python
- Streamlit (UI)
- Ollama (Local LLM)
- Regex (for parsing)
- Session State (for memory)

Input:
Save my walking time at Today(Tuesday) 5pm
Output:
Saved ✅ go for walk (Tuesday 5pm)

Here are your tasks:
1. go for walk → Tuesday 5pm
