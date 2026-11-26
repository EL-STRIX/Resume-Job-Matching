# Resume–Job Matching System

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

## Create Database
Create a PostgreSQL database and apply `schema.sql`:
```bash
createdb resume_matcher
psql -d resume_matcher -f schema.sql
```

## Run the App
Set `DATABASE_URL` and start Flask:
```bash
set DATABASE_URL=postgresql://postgres:<password>@localhost:5432/resume_matcher
flask run
```
Then open `http://127.0.0.1:5000` in your browser.
