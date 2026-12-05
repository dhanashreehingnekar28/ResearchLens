# ResearchLens

**Multi-Agent Market Research, Source Verification & Automated Report Generation Platform**

## Overview

AI Research Brief Generator is a full-stack web application that automates market research using a 7-stage multi-agent AI workflow, real-time web search (Tavily), deterministic + semantic claim verification, human-in-the-loop review, and executive one-page PDF export.

## Free-First Technology Stack

- **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS
- **Backend:** Python + FastAPI + Pydantic
- **AI / LLM:** Google Gemini API (`google-genai`)
- **Web Research:** Tavily Search API (`tavily-python`)
- **Database:** SQLite with SQLAlchemy ORM
- **Authentication:** `bcrypt` password hashing, HTTP-only JWT cookies, Role-Based Access Control (`researcher` & `admin`)
- **PDF Export:** ReportLab (pure Python)

## Multi-Agent Architecture

```
Researcher Request
       │
       ▼
[1. Research Coordinator] ── Orchestrates stages, state, retries
       │
       ▼
[2. Research Planning Agent] ── Dynamic categories, questions, search queries
       │
       ▼
[3. Web Research Agent (Tavily)] ── Real URLs, publishers, dates, content
       │
       ▼
[4. Information Extraction Agent] ── Structured claims, numbers, units, excerpts
       │
       ▼
[5. Fact Verification Agent] ── Deterministic number/excerpt checks + conflict detection
       │
       ▼
[6. Market Analysis Agent] ── Trends, opportunities, challenges, projections
       │
       ▼
[7. Report Generation Agent] ── One-page brief with [S<id>] citations
       │
       ▼
Human Review & Approval ──► Approved PDF Export
```

## Project Structure

```
AI-Research-Brief-Generator/
├── .env.example
├── .gitignore
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── agents/
│   │   │   ├── llm_client.py
│   │   │   └── pipeline.py
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── research.py
│   │   │   ├── reports.py
│   │   │   └── admin.py
│   │   └── services/
│   │       └── pdf_service.py
│   └── tests/
│       └── test_api.py
└── frontend/
    ├── package.json
    ├── index.html
    ├── vite.config.ts
    ├── tailwind.config.js
    └── src/
        ├── App.tsx
        ├── api/client.ts
        ├── context/AuthContext.tsx
        ├── components/
        │   ├── Layout.tsx
        │   └── ProtectedRoute.tsx
        └── pages/
            ├── LandingPage.tsx
            ├── AuthPages.tsx
            ├── DashboardPage.tsx
            ├── NewResearchPage.tsx
            ├── MyResearchPage.tsx
            ├── ResearchDetailPage.tsx
            ├── ProfilePage.tsx
            └── AdminDashboardPage.tsx
```

## Setup & Run Instructions

1. **Configure Environment Variables:**
   Copy `.env.example` to `.env` and set `GEMINI_API_KEY`, `TAVILY_API_KEY`, `SECRET_KEY`, and `DATABASE_URL`.

2. **Start Backend (FastAPI):**
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --port 8000
   ```

3. **Start Frontend (React + Vite):**
   ```powershell
   cd frontend
   npm run dev
   ```

4. **Run Automated Tests:**
   ```powershell
   .\.venv\Scripts\python.exe -m pytest backend\tests\test_api.py -v
   ```
