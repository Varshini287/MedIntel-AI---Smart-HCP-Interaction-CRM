# MedIntel AI — Smart HCP Interaction CRM

An AI-first CRM module for logging Healthcare Professional (HCP) interactions, built for pharma/life-science field representatives. Supports both a structured form and a natural-language chat interface, powered by a LangGraph agent.

## ✨ Features

- **Dual logging modes** — structured form or free-form conversational chat
- **AI agent (LangGraph)** — classifies rep intent and routes to the correct tool
- **5 agent tools** — log, edit, search history, schedule follow-ups, compliance check
- **Persistent storage** — PostgreSQL via SQLAlchemy
- **Fast LLM inference** — Groq API

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React + Redux Toolkit |
| Font | Google Inter |
| Backend | Python, FastAPI |
| AI Agent Framework | LangGraph |
| LLM | Groq — `openai/gpt-oss-20b` |
| Database | PostgreSQL (SQLAlchemy ORM) |

## 🧠 LangGraph Agent — Architecture

The agent receives a rep's natural-language message, classifies its intent, and dispatches to one of five tools:

```
User message → classify_intent() → [log | edit | search | followup | compliance] → tool executes → response
```

### The 5 Tools

1. **`log_interaction`** — Extracts `{hcp_name, topic, summary, sentiment, samples_given}` from raw text via the LLM and writes a new interaction record.
2. **`edit_interaction`** — Takes a correction in natural language, diffs it against the most recent interaction, and updates only the changed fields.
3. **`search_past_interactions`** — Looks up an HCP's interaction history and returns an LLM-generated summary of past visits.
4. **`schedule_followup`** — Detects commitments (e.g. "send samples next week"), extracts a due date, and creates a follow-up task.
5. **`compliance_check`** — Screens interaction notes for risky language (off-label claims, policy violations) and flags them for review.



## 📂 Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app + routes
│   ├── models.py             # SQLAlchemy models (HCP, Rep, Interaction, Followup)
│   ├── schemas.py             # Pydantic request/response schemas
│   ├── database.py             # DB engine + session
│   └── agent/
│       ├── graph.py             # Intent classification + tool routing
│       └── tools.py              # The 5 LangGraph tools
├── requirements.txt
└── .env                          # DATABASE_URL, GROQ_API_KEY (not committed)

frontend/
├── src/
│   ├── components/
│   │   ├── LogInteractionScreen.jsx   # Form/Chat tab switcher
│   │   ├── InteractionForm.jsx          # Structured form mode
│   │   └── ChatInterface.jsx             # Conversational chat mode
│   ├── features/
│   │   ├── interactionsSlice.js           # Redux slice — CRUD
│   │   └── chatSlice.js                    # Redux slice — agent chat
│   ├── api/client.js                        # Axios instance
│   ├── app/store.js                          # Redux store config
│   └── App.jsx
└── index.html                                 # Google Inter font import
```


## ⚙️ Setup & Run

### Prerequisites
- Python 3.11 or 3.12 (⚠️ avoid 3.13+ — some packages lack prebuilt wheels)
- Node.js 18+
- PostgreSQL running locally
- A [Groq API key](https://console.groq.com)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

Create `backend/.env`:
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/hcp_crm
GROQ_API_KEY=your_groq_api_key_here
```

Create the database:
```bash
psql -U postgres -c "CREATE DATABASE hcp_crm;"
```

Run the server:
```bash
uvicorn app.main:app --reload
```
API docs (Swagger): **http://127.0.0.1:8000/docs**

### Frontend

```bash
cd frontend
npm install
npm run dev
```
App runs at **http://localhost:5173** (or the next available port — check your terminal output).

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/interactions` | Create interaction (form mode) |
| GET | `/interactions` | List all interactions |
| GET | `/interactions/{id}` | Get one interaction |
| PUT | `/interactions/{id}` | Update an interaction |
| POST | `/agent/chat` | Send message to LangGraph agent (chat mode) |
| GET | `/hcps` | List HCPs |
| GET | `/followups` | List follow-up tasks |

---



- Developed with AI coding assistance (Claude), per assignment guidelines.
- `gemma2-9b-it` → `openai/gpt-oss-20b` model substitution due to Groq deprecation (see Tech Stack note above).
- CORS is set to allow all origins for local development — restrict this in production.
