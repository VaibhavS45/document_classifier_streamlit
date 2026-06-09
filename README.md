# Document Classifier & Simple Document Intelligence (Lightweight)

This repository contains a lightweight, easy-to-run Streamlit app and test harness that demonstrate
basic document classification, entity extraction, and simple extractive Q&A without heavy ML models.

Purpose: educational AIML internship project — fast to run locally and suitable for GitHub + Streamlit deploy.

What changed from the original:
- Replaced heavy model dependencies with rule-based heuristics so the app runs locally without large model downloads.
- Added sample documents and a simple `run_tests.py` test runner.
- Added CI workflow for running tests on push and a `Procfile` for simple hosting (Streamlit-compatible).

## Contents
- `app.py` — Streamlit app entry
- `main.py` — lightweight classifier + structured output
- `utils.py` — document readers, entity extraction, and simple QA (regex/heuristics)
- `samples/` — small `.txt` sample documents (invoice, resume, whitepaper)
- `run_tests.py` — reads samples and writes `test_results.json`
- `requirements.txt` — minimal dependencies

## Quickstart (local)

1. Clone the repo and change directory:
```
git clone <your-repo-url>
cd Document-Intelligence-AI-Classify-Extract-Data-with-LLMs-main
```

2. Create and activate a virtual environment (Windows PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

3. Install dependencies:
```powershell
pip install -r requirements.txt
```

4. Run tests (quick check):
```powershell
python run_tests.py
```

5. Run the Streamlit app:
```powershell
streamlit run app.py
```

## Run in VS Code
- Open the project in VS Code.
- Use the Run view and select "Run Tests (run_tests.py)" to execute tests.
- Alternatively open an integrated terminal and run the commands above.

## Prepare for GitHub
1. Initialize git, add files, and commit:
```bash
git init
git add .
git commit -m "Initial lightweight document-classifier app"
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

## Deploy to Streamlit Community Cloud
1. Push your repository to GitHub (as above).
2. Sign into https://streamlit.io/cloud with your GitHub account and create a new app.
3. Select the repository and the root folder; set the main file to `app.py` and the Python version if needed.
4. Streamlit will install `requirements.txt` and launch your app.

Alternative hosting: Render, Heroku (use `Procfile`), or a simple VM/container that runs `streamlit run app.py`.

## CI (GitHub Actions)
This repo includes a simple workflow to run `run_tests.py` on pushes/PRs. It verifies that tests execute and `run_tests.py` completes.

## Notes & Next Steps
- This lightweight project is intended for learning and demonstration. For production you can reintroduce model-based pipelines (Hugging Face, spaCy) behind a config toggle.
- Want me to add a sample `README` badge, more sample docs (PDF/DOCX), or an automated deploy step? Ask and I'll add it.

---
Updated for lightweight local execution and easy deployment.

