# AI Resume Analyzer

A clean, production-structured resume analyzer that combines local rule-based checks with Groq's fast LLM to give job seekers actionable, structured feedback.

---

## What It Does

- Extracts text from a PDF resume
- Runs local keyword matching and skill gap detection (no API needed)
- Sends the resume + job description to **Groq (LLaMA 3 70B)** for qualitative analysis
- Returns a structured JSON response with score, strengths, weaknesses, suggestions, and ATS tips
- Displays everything in a clean Streamlit UI

---

## Project Structure

```
ai_resume_analyzer/
├── app/
│   ├── backend/
│   │   └── analyzer.py          # Pipeline orchestrator (PDF → checks → LLM → results)
│   ├── frontend/
│   │   ├── streamlit_app.py     # Streamlit entry point (thin UI layer)
│   │   └── components.py        # Reusable render functions for each result section
│   ├── services/
│   │   └── groq_service.py      # All Groq API logic (prompt, call, parse)
│   └── utils/
│       ├── pdf_reader.py        # PDF text extraction + normalization
│       └── text_analysis.py     # Rule-based keyword and skill matching
├── .env.example                 # Template — copy to .env and add your key
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup & Running

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd ai_resume_analyzer
pip install -r requirements.txt
```

### 2. Add your Groq API key

Copy `.env.example` to `.env` and add your key:

```bash
cp .env.example .env
# Edit .env and set GROQ_API_KEY=your_key_here
```

Get a free API key at [console.groq.com](https://console.groq.com).

### 3. Run the app

```bash
streamlit run app/frontend/streamlit_app.py
```

---

## Key Design Decisions

### Why Groq instead of Hugging Face?
Groq provides fast inference on open-source models (LLaMA 3 70B) with a free tier — no local download, no GPU, and response times under 3 seconds.

### Why structured JSON output?
Rather than returning free-form text that's hard to parse and display, we prompt the model to return a strict JSON schema. This makes the UI code simple and reliable.

### Why rule-based checks alongside the LLM?
LLMs can hallucinate or miss obvious keyword mismatches. Running a fast local keyword/skill check gives us deterministic results we can always trust — the LLM adds depth on top.

### Why keep the frontend thin?
All logic lives in `backend/` and `services/`. The Streamlit file only collects inputs and renders outputs. This makes it straightforward to swap the UI later (e.g., for a FastAPI + React frontend) without touching any business logic.

### Why python-dotenv?
It's the standard way to manage secrets in Python projects. The API key lives in `.env` (gitignored), never in code.

---

## Tech Stack

| Layer     | Tool              | Reason                              |
|-----------|-------------------|-------------------------------------|
| UI        | Streamlit         | Fast to build, easy to demo         |
| LLM       | Groq + LLaMA 3    | Free tier, fast, structured JSON    |
| PDF       | PyPDF2            | Lightweight, no heavy dependencies  |
| Secrets   | python-dotenv     | Standard .env pattern               |
| Analysis  | Custom Python     | Transparent, easy to explain        |
