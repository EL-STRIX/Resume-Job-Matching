import os
import psycopg2


def get_conn():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is not set")
    return psycopg2.connect(database_url)


def add_job(title, description):
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO jobs (title, description) VALUES (%s, %s) RETURNING id",
                    (title, description),
                )
                return cur.fetchone()[0]
    finally:
        conn.close()


def get_job(job_id):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, description, created_at FROM jobs WHERE id = %s",
                (job_id,),
            )
            return cur.fetchone()
    finally:
        conn.close()


def list_jobs():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, description, created_at FROM jobs ORDER BY created_at DESC, id DESC"
            )
            return cur.fetchall()
    finally:
        conn.close()


def delete_job(job_id):
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM jobs WHERE id = %s", (job_id,))
    finally:
        conn.close()


def add_resume(name, raw_text, cleaned_text):
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO resumes (name, raw_text, cleaned_text) VALUES (%s, %s, %s) RETURNING id",
                    (name, raw_text, cleaned_text),
                )
                return cur.fetchone()[0]
    finally:
        conn.close()


def list_resumes():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, raw_text, cleaned_text, created_at FROM resumes ORDER BY id"
            )
            return cur.fetchall()
    finally:
        conn.close()


def save_matches(job_id, matches):
    if not matches:
        return
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.executemany(
                    """
                    INSERT INTO matches (job_id, resume_id, score)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (job_id, resume_id)
                    DO UPDATE SET score = EXCLUDED.score
                    """,
                    [(job_id, resume_id, score) for resume_id, score in matches],
                )
    finally:
        conn.close()


def delete_job_match_by_name(job_id, resume_name):
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM matches m
                    USING resumes r
                    WHERE m.resume_id = r.id
                      AND m.job_id = %s
                      AND r.name = %s
                    """,
                    (job_id, resume_name),
                )
    finally:
        conn.close()


def delete_match(job_id, resume_id):
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM matches WHERE job_id = %s AND resume_id = %s",
                    (job_id, resume_id),
                )
    finally:
        conn.close()


def get_ranked_matches(job_id):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT r.id, r.name, m.score
                FROM matches m
                JOIN resumes r ON r.id = m.resume_id
                WHERE m.job_id = %s
                ORDER BY m.score DESC
                """,
                (job_id,),
            )
            return cur.fetchall()
    finally:
        conn.close()
