# Setup & Troubleshooting Guide — TalentLens AI

This guide walks all three team members through running **TalentLens AI** from scratch—even if you are new to Python or AI.

## 1. Prerequisites
- **Python 3.10 or newer** (tested on Python 3.14.2) — verify with `python --version`.
- **Modern browser:** Google Chrome, Microsoft Edge, or Firefox.
- **No Node.js, Docker, or external database server required!**

## 2. Step-by-Step Setup (Windows PowerShell)

```powershell
# Move into the project directory
cd c:\flutterdevops\projects\AI_Python_Project

# Create an isolated Python virtual environment
python -m venv .venv

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Upgrade pip and install all dependencies
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt

# (Optional) Copy environment template
Copy-Item .env.example .env

# Train and evaluate the real ML classifier (writes backend/artifacts/*)
python backend\scripts\train_model.py

# Verify everything passes automated tests
pytest backend\tests

# Start the application (serves BOTH API and Frontend)
cd backend
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.  
Open **http://127.0.0.1:8000/docs** for interactive FastAPI Swagger docs.

## 3. Step-by-Step Setup (Linux / macOS)

```bash
cd AI_Python_Project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
cp .env.example .env
python backend/scripts/train_model.py
pytest backend/tests
cd backend && uvicorn app.main:app --reload
```

## 4. Configuration (`.env`)
| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `TalentLens AI` | Display name in API metadata |
| `HOST` | `127.0.0.1` | Bind host for Uvicorn |
| `PORT` | `8000` | Server port |
| `CORS_ORIGINS` | localhost origins | Comma-separated allowed browser origins |
| `MAX_UPLOAD_MB` | `5` | Maximum upload size for PDF/DOCX/TXT resumes |
| `DATABASE_PATH` | `data/talentlens.db` | Relative path to SQLite database file |

## 5. Common Errors & Solutions

| Problem | Cause | Solution |
|---|---|---|
| `Activate.ps1 cannot be loaded because running scripts is disabled` | Windows PowerShell execution policy | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or run `.\.venv\Scripts\python.exe` directly without activating. |
| `ModuleNotFoundError: No module named 'app'` | Running `uvicorn` from wrong folder | Make sure you `cd backend` before running `uvicorn app.main:app --reload`. |
| `Cannot connect to the Python backend` | FastAPI server not started | Open a terminal, activate `.venv`, `cd backend`, and start `uvicorn app.main:app --reload`. |
| `This PDF appears to be scanned or image-only` | PDF contains scanned images instead of selectable text | Export a text-based PDF from Word/Google Docs, upload `.docx`/`.txt`, or paste the text directly. |
| `Address already in use` (Port 8000) | Another process already uses port 8000 | Start on a different port: `uvicorn app.main:app --reload --port 8080`, then open `http://127.0.0.1:8080`. |
| Charts look blank | No internet connection blocking CDN | Connect to the internet once (Tailwind/Chart.js/Google Fonts load via CDN). Backend ML inference itself works 100% offline. |
| Want to reset history database | Old demo scans cluttering History | Stop server, delete `data/talentlens.db`, and restart—the schema rebuilds automatically. |
