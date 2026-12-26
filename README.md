# TalentLens AI — Smart AI Resume Analyzer & Career Matcher

> **Academic Field Project — Python with AI**  
> An explainable, offline-ready, full-stack Python NLP & Machine Learning platform that analyzes resumes (PDF, DOCX, TXT, or text), predicts best-fit career tracks, calculates exact TF-IDF Cosine Similarity against Job Descriptions, identifies skill gaps, persists history in SQLite, and includes a print-ready 26-section Academic Project Report.

## Highlights
- **Genuine Python AI/ML (Zero Hardcoded Scores):** TF-IDF (unigrams + bigrams) + Balanced Logistic Regression career-track classifier + Cosine Similarity engine + boundary-safe skill alias normalizer.
- **Cinematic Responsive SaaS UI:** Obsidian dark theme with aurora depth, frosted glassmorphic cards, crisp Light Mode toggle, animated SVG radial gauges, interactive Chart.js visualizations, and full mobile/tablet/desktop responsiveness.
- **Explainable ATS Readiness Rubric:** Transparent 5-component weighted breakdown (Semantic Alignment 30%, Skill Coverage 30%, ATS Structure 15%, Quantified Impact 15%, Action Verbs & Readability 10%).
- **Integrated Academic Project Report:** All 26 academic sections hydrated live with real model evaluation metrics and dedicated A4 `@media print` PDF export.
- **Zero Paid APIs Required:** Runs completely locally on a standard Windows laptop using free open-source libraries.

## Quick Start (Windows PowerShell)

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
python -m pip install -r backend\requirements.txt

# 3. Train & evaluate the ML model (generates artifacts + real metrics.json)
python backend\scripts\train_model.py

# 4. Run automated tests
pytest backend\tests

# 5. Start the full-stack app (FastAPI serves both API + Frontend!)
cd backend
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** for the web application and **http://127.0.0.1:8000/docs** for interactive Swagger API documentation.

## Project Structure

```text
AI_Python_Project/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point & static mount
│   │   ├── config/settings.py   # Environment-driven configuration
│   │   ├── routes/              # analysis.py, history.py, meta.py
│   │   ├── services/            # parser, nlp, ml, skill, scorer, db, pipeline
│   │   ├── models/schemas.py    # Pydantic v2 schemas
│   │   └── utils/helpers.py     # Safe helpers
│   ├── scripts/train_model.py   # Reproducible ML training & evaluation script
│   ├── artifacts/               # Saved joblib models & metrics.json
│   ├── tests/                   # pytest unit & API integration tests
│   └── requirements.txt
├── frontend/
│   ├── index.html               # Cinematic SPA + integrated 26-section report
│   ├── css/                     # styles.css (dark/light) & print.css (A4 PDF)
│   ├── js/                      # project-config, api, ui, charts, report, app
│   └── assets/favicon.svg
├── data/                        # job_roles.csv, skills_taxonomy.json, training data, samples
├── docs/                        # Setup, Technical, User, Deployment, Walkthrough guides
├── reports/project-report.md    # Standalone academic report
├── .env.example
└── .gitignore
```

## Documentation Index
- [Setup & Troubleshooting Guide](docs/README.md)
- [Technical Documentation](docs/TECHNICAL_DOCUMENTATION.md)
- [User Guide](docs/USER_GUIDE.md)
- [Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [Project Walkthrough & Viva Prep](docs/PROJECT_WALKTHROUGH.md)
- [Standalone Project Report](reports/project-report.md)

## Customize Academic Details
Edit `frontend/js/project-config.js` once to set your real project title, team members, roll numbers, teacher name, college, department, and academic year. The in-app Project Report cover page updates automatically.
