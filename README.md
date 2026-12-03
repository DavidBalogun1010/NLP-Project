# Smart Resume Screening Research Prototype

A local research prototype inspired by the Jaiz Bank context. It is not an official Jaiz Bank system, a production recruitment platform, or a tool for live applicant screening.

## Current milestone

Week 1 established the Django project, local environment, account roles, login/logout, and role-protected dashboards. Week 2 added HR-managed illustrative jobs and applicant browsing of open postings. Week 3 added applicant registration and synthetic applications. Week 4 added PDF/DOCX extraction and explicit job-criteria evidence. Week 5 adds a keyword baseline, structured TF-IDF relevance scoring, HR review, manual status updates, and CSV export.

Use synthetic accounts, jobs, and CVs only. The prototype does not make hiring decisions, automatically reject applicants, or automatically shortlist candidates.

## Requirements

- Windows, macOS, or Linux
- Python 3.13 (the initial environment was checked with Python 3.13.2)

Django 5.2 is used because its supported Python range includes Python 3.13. `pypdf` and `python-docx` provide local PDF/DOCX text extraction; scikit-learn provides per-job TF-IDF and cosine similarity; pytest and pytest-django support the test suite. Dependency ranges are listed in `requirements.txt`.

## Local setup (Windows PowerShell)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

The superuser is assigned the HR Admin portal role. Open `http://127.0.0.1:8000/` for the project home page and `http://127.0.0.1:8000/admin/` for local account administration. Do not expose the development server to a public network.

## Docker (local use)

Install and start Docker Desktop with the Linux container engine. For local configuration, copy `.env.example` to `.env` and replace the example secret with a random local value. From the project directory, run:

```powershell
docker compose build
docker compose up -d
docker compose ps
docker compose logs --tail=100 web
```

Open `http://localhost:8000/`. Docker Compose stores the SQLite database and synthetic uploads in separate named volumes (`app_data` and `app_media`), so they survive container recreation. Stop the service with `docker compose down`; this keeps the volumes. `docker compose down -v` deletes the database and uploaded files. The service binds to localhost only and is for local synthetic-data use, not public deployment.

Applicants can register with a username and password, browse open illustrative jobs, and submit one application per job. HR users can manage illustrative jobs, review per-job keyword and proposed relevance scores, inspect criterion evidence and processing status, manually update application status, and export CSV. Scores are job-criteria relevance measures, not probabilities or hiring recommendations; no application is automatically rejected or shortlisted. Only PDF and DOCX uploads up to 5 MB are accepted, and applicants must confirm that each CV is fictional and synthetic. Uploaded files are stored locally under randomized filenames in `media/resumes/`; they are not exposed through public media URLs and are removed when their application is deleted through Django Admin. Full extracted CV text is processed in memory and is not stored. Scanned PDFs are not OCR-processed. CSV exports omit CV text and applicant names. Do not upload real applicant data.

## Tests and evaluation

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Generate the deterministic synthetic evaluation report with:

```powershell
.\.venv\Scripts\python.exe -c "from evaluation.runner import evaluate_all_jobs; from evaluation.reporting import generate_summary_report; report=evaluate_all_jobs(output_dir='reports'); generate_summary_report(report, output_dir='reports')"
```

The command regenerates/loads the synthetic fixtures and writes `reports/evaluation_report.json`, `reports/evaluation_summary.json`, and `reports/evaluation_summary.md`. It does not add real applicant data or claims of hiring effectiveness.

## Privacy and intended use

Use synthetic data only. Do not upload real applicant CVs or use this prototype to make or inform a live recruitment decision. The local demo is not a legal compliance certification. Any future real-data test or deployment requires separate organizational and institutional authorization, privacy/security review, and documented data-handling rules.