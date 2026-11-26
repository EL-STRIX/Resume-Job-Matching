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
    job_ids = request.form.getlist("job_ids", type=int)
    if not job_ids:
        return "Please select at least one job.", 400

    jobs = []
    for jid in job_ids:
        job = db.get_job(jid)
        if not job:
            return "Job not found.", 404
        jobs.append(job)

    files = [f for f in request.files.getlist("resumes") if f and f.filename]
    if not files:
        return "Please upload at least one PDF or DOCX file.", 400

    extracted = []
    for idx, file in enumerate(files):
        try:
            raw_text = nlp.extract_text(file)
        except ValueError as err:
            return str(err), 400
        cleaned_text = nlp.clean_text(raw_text)
        extracted.append((idx, file.filename, cleaned_text))

    for job in jobs:
        jid = job[0]
        job_text = f"{job[1]} {job[2]}"
        ranked = matcher.rank(job_text, [(idx, cleaned) for idx, _, cleaned in extracted])
        score_by_idx = dict(ranked)

        matches_to_save = []
        for idx, name, _ in extracted:
            db.delete_job_match_by_name(jid, name)
            resume_id = db.add_resume(name, "", "")
            matches_to_save.append((resume_id, score_by_idx.get(idx, 0.0)))

        db.save_matches(jid, matches_to_save)

    if len(job_ids) == 1:
        return redirect(url_for("results", job_id=job_ids[0]))
    return redirect(url_for("index"))


@app.route("/results/<int:job_id>")
def results(job_id):
    job = db.get_job(job_id)
    if not job:
        return "Job not found.", 404

    matches = db.get_ranked_matches(job_id)
    return render_template("results.html", job=job, matches=matches)


@app.route("/results/<int:job_id>/delete/<int:resume_id>", methods=["POST"])
def remove_match(job_id, resume_id):
    db.delete_match(job_id, resume_id)
    return redirect(url_for("results", job_id=job_id))
