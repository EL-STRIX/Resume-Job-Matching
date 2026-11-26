# Resume–Job Matching System

A Flask + PostgreSQL web application that scores and ranks uploaded PDF/DOCX resumes against job descriptions using NLP (`0.7 * TF-IDF cosine similarity + 0.3 * spaCy semantic similarity`).

## Features
- Add and delete job postings (with delete confirmation).
- Drag-and-drop or browse to upload multiple `.pdf` or `.docx` resumes and match them against one or more selected jobs.
- Extracts text (including DOCX tables), cleans and lemmatizes with spaCy (`en_core_web_md`), and ranks resumes from highest to lowest Match %.
- Stores match history (`Rank`, `Resume Name`, `Match %`) per job in PostgreSQL without retaining resume text, with support for deleting individual history entries.

## Tech Stack
- **Backend:** Python 3.10+, Flask
- **NLP & Matching:** spaCy (`en_core_web_md`), scikit-learn (`TfidfVectorizer`, `cosine_similarity`)
- **Text Extraction:** `pdfplumber` (PDF), `python-docx` (DOCX)
- **Database:** PostgreSQL + `psycopg2-binary`

## Project Structure
```text
app.py              Flask routes
db.py               PostgreSQL connection and queries
nlp.py              PDF/DOCX text extraction and spaCy cleaning
matcher.py          TF-IDF + semantic scoring and ranking
schema.sql          Database tables and index
requirements.txt    Python dependencies
templates/
  index.html        Add job, upload resumes, and job list
  results.html      Ranked match history table
```

## Setup & Run Guide

### 1. Prerequisites
- Python 3.10+
- PostgreSQL running locally

### 2. Install Dependencies
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

### 3. Create Database & Schema
Create a PostgreSQL database named `resume_matcher` and apply `schema.sql`:
```powershell
createdb -U postgres resume_matcher
psql -U postgres -d resume_matcher -f schema.sql
```

### 4. Configure & Run
Set `DATABASE_URL` (URL-encode any special characters in your password, e.g., `@` → `%40`) and start Flask:

**PowerShell:**
```powershell
$env:DATABASE_URL = "postgresql://postgres:<password>@localhost:5432/resume_matcher"
.\venv\Scripts\flask.exe run
```

**Command Prompt (`cmd`):**
```cmd
set DATABASE_URL=postgresql://postgres:<password>@localhost:5432/resume_matcher
venv\Scripts\flask.exe run
```

Open **http://127.0.0.1:5000** in your browser.
