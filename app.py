from flask import Flask, redirect, render_template, request, url_for

import db
import matcher
import nlp

app = Flask(__name__)


@app.route("/")
def index():
    jobs = db.list_jobs()
    return render_template("index.html", jobs=jobs)


@app.route("/jobs", methods=["POST"])
def create_job():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title or not description:
        return "Job title and description are required.", 400

    db.add_job(title, description)
    return redirect(url_for("index"))


@app.route("/jobs/<int:job_id>/delete", methods=["POST"])
def remove_job(job_id):
    db.delete_job(job_id)
    return redirect(url_for("index"))


@app.route("/resumes", methods=["POST"])
def upload_resumes():
    files = [f for f in request.files.getlist("resumes") if f and f.filename]
    if not files:
        return "Please upload at least one PDF or DOCX file.", 400

    extracted = []
    for file in files:
        try:
            raw_text = nlp.extract_text(file)
        except ValueError as err:
            return str(err), 400
        cleaned_text = nlp.clean_text(raw_text)
        extracted.append((file.filename, raw_text, cleaned_text))

    for name, raw_text, cleaned_text in extracted:
        db.add_resume(name, raw_text, cleaned_text)

    return redirect(url_for("index"))


@app.route("/results/<int:job_id>")
def results(job_id):
    job = db.get_job(job_id)
    if not job:
        return "Job not found.", 404

    resumes = db.list_resumes()
    ranked = matcher.rank(job[2], [(r[0], r[3]) for r in resumes])
    db.save_matches(job_id, ranked)
    matches = db.get_ranked_matches(job_id)
    return render_template("results.html", job=job, matches=matches)
