# Deployment Guide — TalentLens AI

## 1. Local Deployment (Recommended for College Demo)
Single-process deployment where FastAPI serves both the REST API and static frontend:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python backend\scripts\train_model.py
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Visit `http://127.0.0.1:8000`.

## 2. Production Preparation Checklist
1. Copy `.env.example` to `.env` and set production values.
2. Restrict `CORS_ORIGINS` to your deployed frontend URL (never leave `*` in production).
3. Set `APP_ENV=production` and disable `--reload` in Uvicorn.
4. Confirm `backend/artifacts/*.joblib` and `metrics.json` are present (or run `train_model.py` during build).
5. Run `pytest backend/tests` before pushing.

## 3. Cloud Deployment — Render (Free-Tier Friendly)
1. Push this repository to GitHub.
2. Sign in to [Render](https://render.com) → **New +** → **Web Service** → select your repo.
3. Configure:
   - **Environment:** Python 3
   - **Build Command:** `pip install -r backend/requirements.txt && python backend/scripts/train_model.py`
   - **Start Command:** `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add Environment Variables:
   - `APP_ENV=production`
   - `MAX_UPLOAD_MB=5`
   - `CORS_ORIGINS=https://your-app-name.onrender.com`
5. Click **Create Web Service**. Because FastAPI serves `frontend/`, both UI and API go live on the same HTTPS URL.

## 4. Alternative: Split Deployment (Backend on Render/Railway + Frontend on Netlify/Vercel)
- Deploy `backend/` as above.
- Deploy `frontend/` as a static site.
- Add `<script>window.TALENTLENS_API_BASE = "https://your-backend.onrender.com";</script>` before `/static/js/api.js` in `frontend/index.html` and adjust static paths if hosted at domain root rather than `/static/`.
- Add the frontend's HTTPS domain to `CORS_ORIGINS` on the backend.

## 5. Database Considerations
- For single-instance demos, SQLite (`data/talentlens.db`) works reliably.
- Note that ephemeral cloud disks (like free Render tiers) reset SQLite on redeploy. For persistent cloud history, attach a persistent volume or swap `db_service.py` to PostgreSQL (e.g., Supabase / Neon) using `DATABASE_URL`.

## 6. Security Considerations
- **HTTPS:** Always terminate TLS via your hosting provider or Nginx reverse proxy.
- **Upload Safety:** Keep `MAX_UPLOAD_MB=5` and extension allowlist (`.pdf`, `.docx`, `.txt`).
- **Rate Limiting:** For public exposure, add a reverse proxy or `slowapi` rate limiter on `/api/v1/analyze*`.
- **Secrets:** Never commit `.env` or real user resumes (`.gitignore` already excludes `.env` and `data/talentlens.db`).

## 7. Post-Deployment Verification
1. Open `https://<your-url>/api/v1/health` → confirm `"status": "ok"`, `"model_loaded": true`, `"database_ready": true`.
2. Open `https://<your-url>/` → verify dashboard stats load cleanly.
3. Run a sample resume inside **Live AI Demo** → confirm prediction, charts, and History persistence work.
4. Confirm browser DevTools Console has zero errors and `CORS` headers succeed.
