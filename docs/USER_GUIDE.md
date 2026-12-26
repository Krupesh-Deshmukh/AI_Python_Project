# User Guide — TalentLens AI

Welcome to **TalentLens AI (Smart AI Resume Analyzer & Career Matcher)**. This guide is written for students, job seekers, and faculty evaluators with no technical background required.

## 1. Opening the Application
Once the project server is started, open your web browser and visit:
**http://127.0.0.1:8000**

You will see the **Dashboard** with live telemetry confirming the Python AI backend is online.

## 2. Navigating the App
Use the top navigation bar (or menu button on mobile):
- **Dashboard:** Overview of the problem, solution, features, and live system statistics.
- **Live AI Demo:** Analyze a real resume (paste text or upload a file) and view visual AI results.
- **Model Insights:** View the actual accuracy, F1-score, and confusion matrix of the trained ML model.
- **History:** Re-open or delete previous saved analyses.
- **Project Report:** View the complete 26-section academic report ready for PDF printing.
- **Sun / Moon button (top right):** Switch smoothly between **Dark Mode** and **Light Mode**.

## 3. Running the Live AI Demo
1. Click **Live AI Demo** (or **Analyze Resume**).
2. Choose how to enter a resume:
   - **Quick Demo:** Click any sample chip (e.g., *ML / AI Engineer Fresher*, *Full-Stack Web Developer*, *Data Analyst*, or *Early Draft*).
   - **Paste Text:** Paste resume text into the box.
   - **Upload File:** Click **Upload PDF / DOCX**, then drop or select a `.pdf`, `.docx`, or `.txt` file (up to 5 MB).
3. *(Optional)* Select a specific **Target Role** or leave it on **Auto-detect**.
4. *(Optional)* Paste a **Job Description** to unlock direct JD Cosine Similarity and JD keyword-gap matching.
5. Click **Analyze With Python AI Model**.

## 4. Understanding Your Results
- **ATS Score (0–100):** Overall readiness combining semantic alignment, skill coverage, sections, quantified impact, and writing clarity.
- **Role Match (%):** How strongly your resume aligns with the target (or predicted) career track.
- **Skill Coverage (%):** Weighted match against core and preferred skills for that role.
- **JD Similarity (%):** Exact mathematical TF-IDF cosine similarity between your resume and the pasted Job Description.
- **AI Explanation Box:** Plain-English summary explaining *why* you got that score.
- **Charts:**
  - *Top Career Track Matches* compares your top 6 role fits.
  - *ATS Component Radar* highlights which of the 5 areas is strongest or weakest.
  - *Skill Doughnut* visualizes matched vs. missing core and preferred skills.
- **Prioritized Improvement Roadmap:** High, medium, and low priority steps to raise your score immediately.

## 5. Viewing & Saving the Academic Report as PDF
1. Click **Project Report** in the top bar (or **Print / Save PDF** on the Dashboard).
2. Click the **Print / Save as PDF (A4)** button.
3. In your browser's print dialog:
   - Set **Destination** to **Save as PDF**.
   - Set **Paper size** to **A4**.
   - Ensure **Background graphics** is checked for crisp subtle diagram shading.
   - Click **Save**.

All website navigation, buttons, and dark backgrounds are automatically removed so you get a clean academic submission PDF.
