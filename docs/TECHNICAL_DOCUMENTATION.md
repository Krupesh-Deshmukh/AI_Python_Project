# Technical Documentation — TalentLens AI

## 1. Overall System Architecture
TalentLens AI uses a clean, decoupled **Client–Server REST Architecture**:
- **Presentation Tier (`frontend/`):** Static HTML5, Tailwind CSS, modular Vanilla JavaScript (ES/IIFE modules), and Chart.js. Renders the Dashboard, Live AI Demo, Model Insights, Analysis History, and Print-Ready 26-Section Academic Report.
- **API & Business Logic Tier (`backend/app/`):** FastAPI + Uvicorn serving REST endpoints under `/api/v1/*`, plus mounting `frontend/` on `/` so local startup takes one command.
- **AI/ML & Data Tier (`backend/scripts/`, `backend/artifacts/`, `data/`):** Reproducible scikit-learn training pipeline saving serialized `joblib` models and real evaluation metrics (`metrics.json`).
- **Persistence Tier (`data/talentlens.db`):** Built-in SQLite database storing history records and full JSON breakdowns.

## 2. Frontend ↔ Backend Communication
`frontend/js/api.js` wraps browser `fetch()` with timeouts and clear error translation:
- Uses same-origin relative URLs when opened via FastAPI (`http://127.0.0.1:8000`).
- Automatically targets `http://127.0.0.1:8000` if opened via another local port (e.g., VS Code Live Server on `:5500`).
- Sends `application/json` for pasted text analysis and `multipart/form-data` for file uploads.

## 3. REST API Endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Check API, ML model artifacts, and SQLite readiness |
| `GET` | `/api/v1/roles` | Return all 10 career tracks + core/preferred skills |
| `GET` | `/api/v1/samples` | Return preloaded sample resumes & Job Descriptions |
| `GET` | `/api/v1/model-info` | Return genuine saved evaluation metrics from `metrics.json` |
| `GET` | `/api/v1/stats` | Return SQLite aggregate counts/averages + model accuracy |
| `POST` | `/api/v1/analyze` | Analyze pasted resume text (+ optional JD & target role) |
| `POST` | `/api/v1/analyze-file` | Upload PDF/DOCX/TXT resume (+ optional JD & target role) |
| `GET` | `/api/v1/history` | List recent analyses (`?limit=25`) |
| `GET` | `/api/v1/history/{id}` | Retrieve full stored breakdown for replay |
| `DELETE` | `/api/v1/history/{id}` | Remove a record from SQLite |

## 4. Backend Module Breakdown
- `config/settings.py`: Environment-aware configuration, paths, upload limits, and ATS rubric weights.
- `models/schemas.py`: Pydantic v2 validation schemas ensuring clean error codes (`422`) on bad input.
- `services/parser_service.py`: Parses `.pdf` (`pypdf`), `.docx` (`python-docx`, including tables), and `.txt` (multi-encoding safe), rejecting scanned image-only PDFs and oversized files.
- `services/nlp_service.py`: Tech-preserving cleaner (`clean_for_ml`), built-in stopword list (no brittle runtime NLTK downloads), section detector, bullet/metric/action-verb/weak-phrase analyzer.
- `services/skill_service.py`: Loads `data/skills_taxonomy.json`, compiles longest-first boundary-safe regexes, normalizes aliases (`sklearn → scikit-learn`, `postgres → PostgreSQL`), and computes weighted core/preferred skill coverage.
- `services/ml_service.py`: Loads `role_classifier.joblib`, `similarity_vectorizer.joblib`, and `role_vectors.joblib`; computes supervised role probabilities (`predict_proba`) and exact TF-IDF cosine similarity for both career profiles and custom Job Descriptions.
- `services/scorer_service.py`: Computes the transparent 5-component ATS Readiness Score and generates prioritized, evidence-based improvement recommendations.
- `services/db_service.py`: Zero-server SQLite repository using indexed timestamps and parameterized queries (SQL-injection safe).
- `services/pipeline_service.py`: Single orchestrator called by both `/analyze` and `/analyze-file`.

## 5. AI/ML Pipeline & Algorithm Details

### A. Why TF-IDF + Logistic Regression?
- **TF-IDF (Term Frequency–Inverse Document Frequency)** converts variable-length resume text into sparse numeric vectors, boosting distinctive terms (like `pytorch`, `terraform`, `tableau`) while down-weighting common words. Using `ngram_range=(1, 2)` preserves multi-word skills like `machine learning` and `rest apis`. `sublinear_tf=True` prevents keyword-stuffing from dominating.
- **Logistic Regression (`class_weight="balanced"`)** is mathematically well-suited for high-dimensional sparse text features, fast to train and serve on CPU, resistant to overfitting with L2 regularization (`alpha=0.25`, equivalent to `C=4.0`), and produces genuine probability distributions via softmax/logistic calibration.
- **Cosine Similarity** measures the angle between two TF-IDF vectors, making it invariant to document length—ideal for comparing a concise resume against a detailed Job Description.

### B. Hybrid Career Track Match Formula
For each of the 10 career tracks:
- `combined_match = min(100, 0.55 * (classifier_prob * 100) + 0.45 * min(100, raw_cosine_sim * 180))`

### C. Explainable ATS Readiness Score Formula
| Component | Weight | How It Is Calculated |
|---|---|---|
| Semantic Alignment (TF-IDF) | 30% | Blended JD cosine similarity + role profile fit (or role fit alone if no JD) |
| Skill Coverage | 30% | Weighted match across Core (75%) + Preferred (25%) skills (blended with JD skills when JD provided) |
| ATS Structure & Contact | 15% | Email, phone, LinkedIn/GitHub, Summary, Skills, Experience/Projects, Education, Certifications |
| Quantified Impact | 15% | Regex detection of measurable outcomes (`%`, `$`, `ms`, counts, `F1`, `CGPA`); 5+ reaches 100 |
| Action Verbs & Readability | 10% | Optimal length (280–900 words), bullet structure, action verbs, minus weak-phrase penalty |

## 6. Database Schema (`data/talentlens.db`)
Single normalized table `analyses` with columns:
`id` (PK), `candidate_label`, `source_type`, `filename`, `target_role`, `predicted_role`, `prediction_confidence`, `ats_score`, `jd_similarity`, `skill_coverage`, `word_count`, `result_json`, `created_at` (indexed descending).

## 7. Security & Reliability Notes
- Parameterized SQL queries eliminate SQL injection.
- Filenames are sanitized against directory traversal (`../`).
- Frontend escapes all rendered text (`escapeHtml`) to prevent XSS.
- File uploads enforce extension allowlist (`.pdf`, `.docx`, `.txt`) and size cap (`MAX_UPLOAD_MB=5`).
