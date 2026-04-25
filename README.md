# 🚀 KeaBuilder AI Lead Assistant

An AI-powered lead processing system designed for SaaS platforms like **KeaBuilder**.  
This project classifies incoming leads, detects missing/unclear inputs, and generates personalized responses using a **hybrid AI architecture**.

---

## 📌 Features

- ✅ Lead classification: **Hot / Warm / Cold**
- ✅ Lead scoring (0–100)
- ✅ Missing & unclear input detection
- ✅ Personalized response generation
- ✅ **Hybrid AI system (Rule-based + LLM)**
- ✅ Groq LLM integration (optional)
- ✅ Rule-based fallback (reliability)
- ✅ SQLite lead history storage
- ✅ FastAPI backend
- ✅ Streamlit dashboard UI

---

## 📁 Folder Structure

```text
keabuilder-ai-lead-assistant/
│
├── src/ # Backend (FastAPI)
│ ├── init.py
│ ├── main.py # API entry point
│ ├── models.py # Pydantic schemas
│ ├── database.py # DB connection
│ ├── db_models.py # SQLAlchemy models
│ ├── repository.py # DB operations
│ ├── lead_classifier.py # Rule-based classification logic
│ └── ai_provider.py # LLM + fallback response logic
│
├── samples/ # Sample input/output JSONs
│ ├── hot_lead_input.json
│ ├── hot_lead_output.json
│ ├── warm_lead_input.json
│ ├── warm_lead_output.json
│ ├── cold_lead_input.json
│ └── cold_lead_output.json
│
├── streamlit_app.py # Frontend UI (Streamlit)
│
├── requirements.txt
├── README.md
├── .gitignore
└── .env (not included in repo)
```

---

## 🧠 System Architecture

```text
Streamlit UI
     ↓
FastAPI Backend
     ↓
Rule-Based Lead Classifier
     ↓
Decision Layer:
   → If complete input → Groq LLM
   → If incomplete → Rule-based fallback
     ↓
Response Generation
     ↓
SQLite Database
     ↓
Dashboard Output
```

---

## ⚙️ AI Strategy

This system follows a hybrid AI approach:

### 🔹 Rule-Based Logic (Decision Layer)

Used for:
- Lead scoring
- Lead classification
- Missing field detection
- Unclear field detection

👉 Ensures reliability, consistency, and deterministic behavior

---

### 🔹 LLM (Groq) – Response Generation

Used for:
- Human-like, personalized responses

👉 Triggered only when:
- No missing fields
- No unclear fields
- API is available

---

### 🔹 Fallback System (Safety Layer)

Used when:
- Missing inputs exist
- Inputs are unclear
- LLM fails or times out

👉 Ensures system never breaks and always returns a valid response

---

### 👉 System uses template-based responses

#### 📥 Sample Inputs & Outputs
##### 🔥 Hot Lead (LLM)
{
  "lead_status": "hot",
  "response_source": "llm"
}
##### 🌤️ Warm Lead (LLM)
{
  "lead_status": "warm",
  "response_source": "llm"
}
##### ❄️ Cold Lead (Fallback)
{
  "lead_status": "cold",
  "response_source": "fallback"
}

---

### 🛠️ Tech Stack
Backend: FastAPI
Frontend: Streamlit
Database: SQLite + SQLAlchemy
Validation: Pydantic
AI: Groq (LLM)
Environment: python-dotenv

---

### 🚀 How to Run
1. Clone the repository
git clone https://github.com/PrashantGupta77/AI-Lead_Assistant-KeaBuilder.git
cd AI-Lead_Assistant-KeaBuilder
2. Install dependencies
pip install -r requirements.txt
3. Setup environment variables

    Create .env file:

    GROQ_API_KEY=your_api_key_here
4. Run backend
uvicorn src.main:app --reload
5. Run frontend
streamlit run app.py

---

### 📡 API Endpoints

#### POST /process-lead

Processes lead input and returns classification + response.

#### GET /leads/history

Returns recent lead processing history.

---

### 📊 Example Response
{
  "lead_score": 95,
  "lead_status": "hot",
  "missing_fields": [],
  "unclear_fields": [],
  "personalized_response": "...",
  "recommended_action": "sales_call",
  "response_source": "llm"
}

---

### 🎯 Key Design Decisions
Used rule-based logic for classification to ensure deterministic behavior
Used LLM only for response generation where creativity is required
Added fallback system to handle failures and incomplete inputs
Ensured clean separation of concerns (API, logic, DB, UI)

---

### 🔮 Future Improvements
Multi-user authentication
CRM integration
Automated follow-up workflows
Advanced intent detection (LLM-based)
Vector search for lead similarity

---

### 👨‍💻 Author
Prashant Gupta

---

### 🎥 Demo

https://www.loom.com/share/274f6ff1d614460aa999c96a876cee28

