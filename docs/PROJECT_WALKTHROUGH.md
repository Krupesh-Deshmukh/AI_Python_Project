# Project Walkthrough, Demo Script & Viva Preparation

## Part A: Presentation Walkthrough (13 Key Questions)

1. **What problem are we solving?**  
   Students and freshers get silently rejected by automated Applicant Tracking Systems (ATS) without knowing what skills, keywords, sections, or measurable achievements their resumes are missing—or which tech career track fits them best.
2. **Why did we select this project?**  
   Every student in our college faces placements and internships. Combining resume screening with explainable Python AI solves a real, relatable problem while demonstrating NLP, supervised ML, REST APIs, databases, and UI/UX together.
3. **How does the application work?**  
   Users paste resume text or upload a PDF/DOCX/TXT file (plus an optional Job Description). The Python FastAPI backend parses, cleans, vectorizes, classifies, scores, saves the result in SQLite, and returns structured JSON rendered as interactive gauges, charts, skill chips, and prioritized tips.
4. **Which technologies did we use?**  
   Python 3, FastAPI, Uvicorn, Pydantic, scikit-learn, NumPy, Pandas, joblib, pypdf, python-docx, SQLite, pytest, HTML5, Tailwind CSS, Vanilla JavaScript, and Chart.js.
5. **What is the role of Python?**  
   Python powers the entire backend: document parsing, NLP preprocessing, ML model training and inference, mathematical cosine similarity, ATS rubric calculation, SQLite storage, and REST API serving.
6. **Where is AI implemented?**  
   Inside `backend/scripts/train_model.py`, `backend/app/services/nlp_service.py`, `skill_service.py`, and `ml_service.py`—specifically TF-IDF vectorization, Logistic Regression classification, cosine similarity ranking, and NLP signal extraction.
7. **Which algorithm is used and why?**  
   **TF-IDF (unigrams + bigrams) + Balanced Logistic Regression**, paired with **Cosine Similarity**. It is fast on CPU, interpretable, outputs calibrated class probabilities, handles high-dimensional sparse text well, and requires zero paid API keys.
8. **How does the AI process input?**  
   Raw document → text extraction → whitespace/symbol normalization (keeping `C++`, `Node.js`, `CI/CD`) → stopword removal → TF-IDF vectorization → Logistic Regression probabilities + Cosine Similarity → skill taxonomy matching → weighted ATS scoring → actionable tips.
9. **How does the frontend communicate with Python?**  
   Through asynchronous REST API calls using the browser's `fetch()` function (`POST /api/v1/analyze` for text, `POST /api/v1/analyze-file` for uploads, and `GET`/`DELETE` for stats, metrics, and history).
10. **What happens behind the scenes when a user clicks "Analyze"?**  
    The JS client validates input and sends it to FastAPI. Pydantic checks schema bounds. `pipeline_service.py` extracts text, runs NLP cleaning, calls the loaded `joblib` models, extracts canonical skills, computes JD similarity and the 5-part ATS rubric, writes a row to SQLite, and returns JSON in milliseconds. The UI updates the gauges, Chart.js graphs, badges, and roadmap.
11. **What are the expected benefits?**  
    Faster self-review before placements, clear role-alignment feedback, zero subscription cost, offline privacy, and transparent explanations students can trust and learn from.
12. **What are the limitations?**  
    Image-only scanned PDFs need OCR (flagged gracefully instead of faking scores); lexical TF-IDF cannot reason like a human recruiter; trained on a curated 200-profile academic corpus rather than enterprise hiring logs.
13. **What improvements can be made in the future?**  
    Add Tesseract OCR, sentence-transformer semantic embeddings, user accounts, side-by-side resume diffing, and batch faculty screening for placement cells.

---

## Part B: 3–5 Minute Live Project Demo Script

- **0:00 – 0:45 | Hook & Dashboard:** Introduce the team and the ATS black-box problem. Show the **Dashboard** with live Python telemetry badge, real hold-out accuracy from `metrics.json`, and toggle Dark/Light mode briefly.
- **0:45 – 2:15 | Live AI Demo (Strong vs. Weak Contrast):**
  1. Click **Live AI Demo** → click the **ML / AI Engineer Fresher** sample chip → click **Analyze With Python AI Model**. Point out the animated ATS gauge, predicted role confidence, Top Career Matches bar chart, matched vs. missing skills, JD Cosine Match, and AI Explanation.
  2. Next, click the **Early Draft (Needs Polish)** chip → analyze again. Show how the real Python model drops the score, flags weak phrases ("hardworking student", "helped make"), spots missing metrics/sections, and gives actionable fixes!
- **2:15 – 3:00 | Model Insights & Transparency:** Open **Model Insights**. Show the verified hold-out accuracy, weighted F1, Top-3 accuracy, 5-fold CV score, and the green/rose confusion matrix—proving real evaluation, not fake numbers.
- **3:00 – 3:45 | History & SQLite Proof:** Open **History**, showing both scans just saved inside SQLite. Click **View** on the first scan to reload it instantaneously.
- **3:45 – 4:30 | Academic Report & Print PDF:** Open **Project Report**, scroll briefly over the SVG diagrams and live metrics table, then click **Print / Save as PDF (A4)** to preview the clean academic layout.

---

## Part C: Beginner-Friendly Glossary
- **API (Application Programming Interface):** A structured messenger letting the web UI ask Python to run AI calculations.
- **ATS (Applicant Tracking System):** Automated software recruiters use to parse, rank, and filter resumes.
- **TF-IDF:** A scoring method that highlights words important to a specific document while ignoring overly common words.
- **n-gram (Unigram / Bigram):** Single words (`python`) and 2-word phrases (`machine learning`) treated as features.
- **Cosine Similarity:** Measures the angle between two text vectors from `0` (unrelated) to `1` (identical direction), regardless of length.
- **Logistic Regression:** A supervised ML algorithm that predicts probabilities across categories (here: 10 career tracks).
- **Stratified Split / K-Fold CV:** Splitting data so every role is fairly represented in both training and testing folds.
- **F1-Score:** Harmonic mean of Precision and Recall—balances false positives and false negatives.
- **Confusion Matrix:** Grid comparing actual roles vs. model-predicted roles to reveal exactly where mistakes happen.
- **SQLite:** A lightweight relational database stored as a single local file (`data/talentlens.db`).
- **Pydantic:** Python library that validates incoming API data types and lengths automatically.
- **CORS:** Browser security rule controlling which website origins may call the backend API.

---

## Part D: 22 Viva Questions & Answers

1. **Q: Why did you choose FastAPI instead of Flask?**  
   *A:* FastAPI provides built-in Pydantic validation, automatic interactive Swagger docs (`/docs`), async support, and cleaner modular type annotations out of the box.
2. **Q: Are your AI scores real or hardcoded?**  
   *A:* 100% real. Every prediction comes from `scikit-learn` `joblib` artifacts trained by `backend/scripts/train_model.py`, cosine similarity is computed mathematically, and the ATS rubric sums 5 transparent measured components.
3. **Q: Why not just use ChatGPT/OpenAI API?**  
   *A:* External LLM APIs cost money, need internet, risk leaking student resumes, and behave as black boxes we cannot evaluate with a confusion matrix or explain mathematically in viva.
4. **Q: What happens if someone enters "C++" or "Node.js" in a resume?**  
   *A:* Our custom regex in `nlp_service.py` keeps `+`, `#`, `.`, `/`, and `-` intact inside tokens so tech skills are never stripped out.
5. **Q: How do you avoid false positives like matching "R" inside "React"?**  
   *A:* `skill_service.py` compiles boundary-aware, longest-first regex patterns with special guards for short languages (`C`, `R`, `Go`).
6. **Q: What is the difference between Core Skills and Preferred Skills?**  
   *A:* Core skills are weighted 75% of role skill coverage because they are essential; preferred skills are weighted 25% as bonus differentiators.
7. **Q: Why use `sublinear_tf=True` in TF-IDF?**  
   *A:* It applies `1 + log(tf)` scaling so repeating the same keyword 10 times does not unfairly overwhelm balanced resumes.
8. **Q: Why use `class_weight="balanced"` in Logistic Regression?**  
   *A:* It ensures no career class dominates predictions even if future training datasets become slightly imbalanced.
9. **Q: What is the difference between Accuracy and F1-Score?**  
   *A:* Accuracy is overall percentage correct; F1 balances Precision (few false alarms) and Recall (few missed positives) per class.
10. **Q: Why report Top-3 Accuracy as well?**  
    *A:* Tech roles like Backend, Full-Stack, and Software Engineer naturally overlap. Top-3 accuracy shows whether the true role ranks among the model's top three suggestions.
11. **Q: How do you prevent data leakage during evaluation?**  
    *A:* We hold out 20% stratified unseen samples before fitting the evaluation classifier, and separately run 5-fold cross-validation. Only after recording real metrics do we refit the production model on all 200 profiles.
12. **Q: How do you handle scanned PDFs?**  
    *A:* `pypdf` checks extracted character count. If under 40 characters, `parser_service.py` raises a clear `DocumentParseError` (HTTP 400) explaining that the PDF appears image-only.
13. **Q: What HTTP status codes does your API return?**  
    *A:* `200` on success, `400` for bad/unsupported file uploads, `404` when a history ID doesn't exist, `422` for Pydantic validation failures, and `500` for unexpected server errors.
14. **Q: How is SQLite protected from SQL injection?**  
    *A:* Every query in `db_service.py` uses parameterized placeholders (`?`) rather than string interpolation.
15. **Q: How does the app prevent XSS attacks in the browser?**  
    *A:* All dynamic text from resumes, filenames, or API responses passes through `UI.escapeHtml()` before DOM insertion.
16. **Q: Why do you keep both `predicted_role` and `effective_target_role`?**  
    *A:* `predicted_role` is what the ML model thinks fits best; `effective_target_role` respects the user's chosen benchmark role (or falls back to the prediction if left on Auto-detect).
17. **Q: How does the PDF report hide navigation buttons automatically?**  
    *A:* `frontend/css/print.css` uses `@media print` rules with `@page { size: A4; }` to hide UI chrome, force black-on-white typography, add cover/section page breaks, and keep tables and diagrams intact.
18. **Q: Why use SVG for the architecture diagrams inside the report?**  
    *A:* Vector SVGs stay razor-sharp at any zoom level and print reliably to PDF even offline without needing external diagram scripts.
19. **Q: How did you structure the codebase for maintainability?**  
    *A:* Layered architecture: `routes/` handles HTTP, `services/` handles business/AI logic, `models/` handles schemas, `config/` handles settings, and `frontend/js/` splits API, charts, UI, report, and controller logic.
20. **Q: What automated tests did you write?**  
    *A:* `test_ml_pipeline.py` (unit tests for cleaning, skills, sections, probability bounds) and `test_api.py` (integration tests for health, metadata, text analysis, file uploads, invalid inputs, and history CRUD).
21. **Q: How could you improve the model's semantic understanding?**  
    *A:* By combining TF-IDF with dense sentence-transformer embeddings (such as `all-MiniLM-L6-v2`) to recognize paraphrased experience beyond exact word overlap.
22. **Q: How does this run without Node.js?**  
    *A:* FastAPI mounts `frontend/` via `StaticFiles` and serves `index.html` directly on `/`, keeping setup simple for every team member on Windows.

---

## Part E: Team Responsibilities (3 Students)

- **Student 1 — AI/ML & Data Lead:** Curated `data/*` datasets & skill taxonomy, wrote `train_model.py`, `nlp_service.py`, `ml_service.py`, `skill_service.py`, and ML unit tests.
- **Student 2 — Backend & Database Lead:** Designed FastAPI architecture, `config/`, `routes/`, `parser_service.py`, `scorer_service.py`, `db_service.py`, `pipeline_service.py`, API tests, and `DEPLOYMENT_GUIDE.md`.
- **Student 3 — Frontend, UI/UX & Report Lead:** Built cinematic responsive HTML/Tailwind/CSS UI, dark/light themes, Chart.js visuals, `print.css` A4 report, `USER_GUIDE.md`, and `PROJECT_WALKTHROUGH.md`.
