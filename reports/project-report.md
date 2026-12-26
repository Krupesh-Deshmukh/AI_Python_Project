# Academic Field Project Report — TalentLens AI

**Project Title:** Smart AI Resume Analyzer & Career Matcher  
**Subject:** Python with AI (Academic Field Project)  
**College:** [College Name]  
**Department:** [Department Name]  
**Academic Year:** [Academic Year]  
**Subject Teacher:** [Subject Teacher Name]

| # | Student Name | Roll No. | Primary Role |
|---|---|---|---|
| 1 | [Student Name 1] | [Roll No. 1] | AI/ML & Data Lead |
| 2 | [Student Name 2] | [Roll No. 2] | Backend & Database Lead |
| 3 | [Student Name 3] | [Roll No. 3] | Frontend, UI/UX & Report Lead |

---

## 1. Abstract
**TalentLens AI (Smart AI Resume Analyzer & Career Matcher)** is a full-stack Python NLP and Machine Learning application designed to demystify automated resume screening. Users upload PDF, DOCX, or TXT resumes (or paste text) alongside an optional Job Description. The backend executes tech-preserving NLP preprocessing, **TF-IDF Cosine Similarity**, a **Balanced Logistic Regression** career-track classifier, boundary-aware skill extraction, and a transparent 5-component ATS Readiness Rubric—persisting results in SQLite and rendering interactive Chart.js analytics with zero paid API dependencies.

## 2. Introduction
Recruiters increasingly rely on Applicant Tracking Systems (ATS) to screen applications before human review. While efficient, these systems offer little visibility to students preparing for placements. This field project integrates practical Python development, classical NLP, supervised machine learning, REST API architecture, SQLite persistence, and modern UI/UX into a practical career-readiness product.

## 3. Problem Statement
Early-career candidates frequently receive silent rejections because their resumes omit core technical skills, standard ATS sections, or measurable outcomes, or target misaligned career tracks. Commercial checkers either charge subscription fees or operate as black boxes unsuitable for academic inspection.

## 4. Objectives
- Extract text reliably from PDF, DOCX (including tables), and TXT resumes with graceful validation.
- Preserve critical technical symbols (`C++`, `C#`, `Node.js`, `CI/CD`) during NLP cleaning.
- Train and rigorously evaluate a genuine multi-class career-track classifier using stratified splits.
- Compute exact TF-IDF cosine similarity for resume-to-role and resume-to-JD matching.
- Provide an explainable ATS readiness breakdown and prioritized upskilling recommendations.
- Deliver a responsive, cinematic UI with persistent SQLite history and A4 print-ready academic reporting.

## 5. Existing System vs. Proposed System
- **Existing Systems:** Manual review (slow, subjective), naive substring keyword counters (high false positives), or paid cloud LLM wrappers (expensive, internet-dependent, hard to audit).
- **Proposed System:** Offline-ready, explainable hybrid ML + NLP platform exposing modular FastAPI endpoints, real evaluation metrics, SQLite history, and printable academic documentation.

## 6. System Requirements & Technology Stack
- **Hardware:** Dual-core CPU, 4+ GB RAM (8 GB recommended), 500 MB free disk space.
- **Software:** Windows 10/11 (or Linux/macOS), Python 3.10+ (verified on Python 3.14.2), modern browser.
- **Backend:** FastAPI, Uvicorn, Pydantic v2, Python `sqlite3`, `pypdf`, `python-docx`, `python-multipart`, `python-dotenv`.
- **AI/ML:** `scikit-learn` (`TfidfVectorizer`, `LogisticRegression`, `cosine_similarity`), `NumPy`, `Pandas`, `joblib`.
- **Frontend:** HTML5, Tailwind CSS, Vanilla JS (modular), Chart.js, custom CSS (`styles.css`, `print.css`).
- **Testing:** `pytest`, `httpx` (`TestClient`).

## 7. Methodology & Algorithms
1. **Dataset Construction:** 200 distinct labeled profiles across 10 balanced tech career tracks (20 per role) in `data/resume_training_data.csv`, plus structured role profiles in `data/job_roles.csv` and categorized skill/alias taxonomy in `data/skills_taxonomy.json`.
2. **Preprocessing (`nlp_service.py`):** Normalizes whitespace, removes URLs/emails and stopwords, preserves tech symbols (`+`, `#`, `.`, `/`, `-`), detects standard ATS sections, bullets, action verbs, weak phrases, and quantified outcome metrics.
3. **Feature Engineering & Model (`train_model.py`):** `TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, max_features=4500)` paired with `LogisticRegression(alpha=0.25, max_iter=1000, class_weight="balanced")` (verified equivalent to `C=4.0`).
4. **Skill Extraction (`skill_service.py`):** Boundary-safe, longest-first compiled regex matcher preventing false positives on short languages (`C`, `R`, `Go`) and resolving aliases (`sklearn → scikit-learn`, `postgres → PostgreSQL`).
5. **Explainable ATS Score (`scorer_service.py`):**
   - Semantic Alignment (TF-IDF): **30%**
   - Skill Coverage (75% Core / 25% Preferred; blended with JD if supplied): **30%**
   - ATS Structure & Contact Info: **15%**
   - Quantified Impact Signals: **15%**
   - Action Verbs & Readability: **10%**

## 8. Database Design (SQLite — `data/talentlens.db`)
Single normalized table `analyses` with indexed `created_at DESC`:
`id` (PK), `candidate_label`, `source_type`, `filename`, `target_role`, `predicted_role`, `prediction_confidence`, `ats_score`, `jd_similarity`, `skill_coverage`, `word_count`, `result_json`, `created_at`.

## 9. Verified Evaluation Results (`backend/artifacts/metrics.json`)
- **Trained On:** 2026-12-25 (`backend/scripts/train_model.py`)
- **Dataset Size:** 200 labeled profiles across 10 career tracks (160 train / 40 stratified hold-out test)
- **TF-IDF Vocabulary Size:** 4,137 unigram + bigram features
- **Hold-Out Accuracy (20% unseen):** **72.5%**
- **Hold-Out Weighted Precision:** **75.2%**
- **Hold-Out Weighted Recall:** **72.5%**
- **Hold-Out Weighted F1-Score:** **72.3%**
- **Hold-Out Top-3 Role Accuracy:** **95.0%**
- **5-Fold Stratified CV F1-Score:** **69.7% ± 6.8%** (fold scores: `0.7357, 0.7961, 0.7090, 0.6273, 0.6162`)

### Per-Class Hold-Out Metrics (Support = 4 per class)
| Career Track | Precision | Recall | F1-Score |
|---|---|---|---|
| Backend Developer | 40.0% | 50.0% | 44.4% |
| Data Analyst | 80.0% | 100.0% | 88.9% |
| Data Scientist | 75.0% | 75.0% | 75.0% |
| DevOps Engineer | 100.0% | 75.0% | 85.7% |
| Frontend Developer | 75.0% | 75.0% | 75.0% |
| Full-Stack Developer | 60.0% | 75.0% | 66.7% |
| Machine Learning Engineer | 80.0% | 100.0% | 88.9% |
| QA & Test Engineer | 66.7% | 50.0% | 57.1% |
| Software Engineer | 75.0% | 75.0% | 75.0% |
| UI/UX Designer | 100.0% | 50.0% | 66.7% |

*Error Analysis:* Misclassifications reflect natural domain overlap—for instance, `Backend Developer` overlapped with `Full-Stack Developer` and `Software Engineer`, while `Data Scientist` overlapped once with `Data Analyst`. That is why **Top-3 Role Accuracy (95.0%)** is highly informative for real student career guidance.

## 10. Limitations & Future Scope
- **Limitations:** Image-only scanned PDFs require OCR and are rejected gracefully; lexical TF-IDF cannot capture deep semantic paraphrasing; curated 200-sample dataset is smaller than enterprise corpora.
- **Future Scope:** Tesseract OCR fallback, sentence-transformer embeddings (`all-MiniLM-L6-v2`), user accounts & resume diffing, and batch faculty screening for placement cells.

## 11. Conclusion
TalentLens AI proves that classical NLP, interpretable machine learning, modular FastAPI engineering, and cinematic responsive UI/UX can combine into a practical, reproducible, zero-cost academic product suitable for real placement preparation and live viva demonstration.

## 12. References
1. Pedregosa et al., *Scikit-learn: Machine Learning in Python*, JMLR 12, pp. 2825–2830, 2011.
2. FastAPI Documentation — https://fastapi.tiangolo.com/
3. Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft).
4. Chart.js Documentation — https://www.chartjs.org/docs/latest/
5. pypdf & python-docx Documentation — https://pypdf.readthedocs.io/ & https://python-docx.readthedocs.io/
6. SQLite Documentation — https://www.sqlite.org/docs.html
