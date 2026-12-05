# ResearchLens – 2:30 Academic Demonstration Recording Guide (KJSIT)

## 1. Recording & Export Settings
- **Resolution:** 1920 × 1080 (16:9)
- **Format:** MP4 (H.264)
- **Recommended Tool:** OBS Studio (free, open-source)
- **Subtitles:** Import [`docs/demo_subtitles.srt`](demo_subtitles.srt) into your video editor (e.g., CapCut, DaVinci Resolve, or Shotcut) with white text, subtle dark translucent background, bottom-center placement.
- **Privacy Check:** Do **not** show `.env`, API keys, passwords, or backend logs containing secrets.

---

## 2. Application Screens to Record
1. Landing Page (`http://localhost:5174/`)
2. Login Page (`http://localhost:5174/login`)
3. Researcher Dashboard (`http://localhost:5174/dashboard`)
4. New Research Form (`http://localhost:5174/research/new`)
5. Live Research Progress & Multi-Agent Stages (`http://localhost:5174/research/<id>`)
6. Claims, Evidence Inspection Modal & Sources Tabs (`http://localhost:5174/research/<id>`)
7. Report Review, Approval & PDF Export (`http://localhost:5174/research/<id>`)

---

## 3. Scene-by-Scene Script & Timing

### Scene 1: Introduction (0:00–0:15)
- **Screen:** ResearchLens Landing Page (`/`).
- **Narration:**
  > "Hello everyone. Today I am presenting ResearchLens, an intelligent research and brief generation system. It is designed to simplify the process of collecting information, verifying facts and preparing structured research reports."
- **Caption:** `ResearchLens – An Intelligent Research and Brief Generation System`

### Scene 2: Problem Statement (0:15–0:35)
- **Screen:** Scroll briefly or switch to the New Research input interface (`/research/new`).
- **Narration:**
  > "Traditional market research requires searching multiple websites, collecting statistics, checking sources and preparing reports manually. This process can be time-consuming and may lead to unsupported or inconsistent information. ResearchLens aims to make this process more organized and efficient."
- **Caption:** `Problem: Time-consuming research, scattered information and unsupported claims.`

### Scene 3: Authentication and Dashboard (0:35–0:55)
- **Screen:** Login Page (`/login`) → Sign in → Researcher Dashboard (`/dashboard`) & My Research (`/research`).
- **Narration:**
  > "The application includes secure user authentication and role-based access. After logging in, researchers can access their dashboard, create research projects and manage previously generated reports."
- **Caption:** `Secure Authentication | Researcher Dashboard | Research History`

### Scene 4: Research Workflow (0:55–1:35)
- **Screen:** Enter a real topic (e.g., *Indian Electric Vehicle Market*, *India*, *2024-2026*, *Standard*) → Click **Launch Research Workflow** → Show live multi-agent execution stages updating on `/research/<id>`.
- **Narration:**
  > "The main feature of ResearchLens is its multi-agent research workflow. The research planning stage identifies important questions. The web research agent collects relevant information using Tavily. The information extraction stage identifies important facts and statistics. The verification stage checks whether the claims are supported by their sources. Finally, the analysis and report generation stages organize the findings into a structured research brief."
- **Caption:** `Research Planning → Web Research → Information Extraction → Fact Verification → Market Analysis → Report Generation`

### Scene 5: Evidence Checking and Generated Report (1:35–2:00)
- **Screen:** Open **Claims** tab, show verification statuses (`Verified`, `Needs Review`, `Conflicting`, `Unverified`), click a statistic to open the **Evidence Inspection** modal, then show the **Research Brief & Review** tab and **Export PDF** button.
- **Narration:**
  > "An important part of this system is evidence checking. Each important claim is associated with supporting source information. Unsupported or conflicting claims are flagged for further review. The generated report includes source references so users can inspect the original information."
- **Caption:** `Evidence-Based Research | Source Citations | Claim Verification`

### Scene 6: Responsible AI Usage (2:00–2:15)
- **Screen:** Show **Edit Report**, **Approve**, and **Reject** controls, plus clickable source URLs.
- **Narration:**
  > "ResearchLens also follows responsible AI practices. It avoids unnecessary personal information, maintains source citations and includes a human review step before a report is approved for publication."
- **Caption:** `Responsible AI | Source Transparency | Human Approval`

### Scene 7: Conclusion (2:15–2:30)
- **Screen:** Show the approved brief, return to `/dashboard`, and end on the ResearchLens header.
- **Narration:**
  > "Overall, ResearchLens combines AI-powered research, evidence verification and report generation into one platform. Its goal is to make research more efficient, organized and transparent. Thank you."
- **Caption:** `ResearchLens – Making Research More Organized, Efficient and Transparent.`
