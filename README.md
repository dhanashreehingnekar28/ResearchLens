# ResearchLens – An Intelligent Research and Brief Generation System

## Live Demo : https://frontend-drab-nu-24.vercel.app/

### 1. Problem Statement

Market research often requires collecting information from multiple websites, identifying relevant statistics, checking their reliability and preparing a structured report. Performing these activities manually takes time and can lead to unsupported claims, inconsistent figures and incorrect information.

ResearchLens addresses this problem by automating the research process through a multi-agent AI workflow that collects information, extracts important findings, checks supporting evidence and generates a concise research brief with source citations.

### 2. Approach and Implementation

ResearchLens is developed as a web-based application using React, TypeScript, Python, FastAPI and SQLite. It integrates Google Gemini for AI-powered processing and Tavily for web research.

The system uses specialized agent responsibilities:

- **Research Planning:** Understands the topic and prepares research questions.
- **Web Research:** Searches for relevant information from online sources.
- **Information Extraction:** Extracts statistics, facts and important findings.
- **Fact Verification:** Checks claims against available source evidence and flags unsupported or conflicting information.
- **Market Analysis:** Identifies trends, opportunities and challenges.
- **Report Generation:** Produces a structured research brief with citations.

The application also includes user authentication, role-based access, research history, report editing and PDF export. A human review and approval step is included before a report is considered final.

### 3. Evidence Checking and Evaluation

A test set of 20–30 research questions will be used to evaluate the system across different topics.

The evaluation will record:
- Whether the retrieved information is relevant.
- Whether the cited source supports the claim.
- Whether numerical values and reporting periods match.
- Whether unsupported or conflicting claims are identified.
- Whether the generated brief accurately represents the collected evidence.

Correct and incorrect responses will be documented to identify limitations and areas for improvement. Actual evaluation results will be reported rather than assumed.

### 4. Responsible Use

ResearchLens follows responsible AI practices:

- No unnecessary personal information is included in research prompts.
- Sources are cited and linked to original websites.
- Unsupported claims are flagged instead of being presented as verified facts.
- Retrieved web content is treated as untrusted information.
- Human review and approval are required before final publication.
- AI-generated interpretations are distinguished from source-supported facts.

### 5. Limitations and Improvements

Research quality depends on source availability, accessibility and the reliability of retrieved information. Conflicting statistics and inaccessible websites can affect the results. The system addresses these limitations through evidence inspection, verification statuses and human review.

Future improvements include stronger source comparison, broader research coverage and more extensive evaluation across industries.

### 6. Conclusion

ResearchLens demonstrates how multiple AI-agent responsibilities can work together to simplify market research. By combining automated information gathering, evidence checking and human review, the platform aims to make research more organized, transparent and efficient.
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
