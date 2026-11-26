from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from nlp import clean_text, nlp


def rank(job_text, resumes):
    if not resumes:
        return []

    cleaned_job = clean_text(job_text)
    if not cleaned_job:
        return [(resume_id, 0.0) for resume_id, _ in resumes]

    resume_texts = [(text or "").strip() for _, text in resumes]
    docs = [cleaned_job] + resume_texts

    try:
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            token_pattern=r"(?u)[a-zA-Z0-9][a-zA-Z0-9+#.]*",
            sublinear_tf=True,
        )
        tfidf_matrix = vectorizer.fit_transform(docs)
        tfidf_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    except ValueError:
        tfidf_scores = [0.0] * len(resumes)

    job_doc = nlp(cleaned_job)
    results = []

    for idx, (resume_id, _) in enumerate(resumes):
        text = resume_texts[idx]
        if not text:
            results.append((resume_id, 0.0))
            continue

        tfidf_score = max(0.0, float(tfidf_scores[idx]))
        res_doc = nlp(text)
        if job_doc.has_vector and res_doc.has_vector:
            semantic_score = max(0.0, min(1.0, float(job_doc.similarity(res_doc))))
        else:
            semantic_score = 0.0

        final_score = round((0.7 * tfidf_score + 0.3 * semantic_score) * 100, 2)
        results.append((resume_id, final_score))

    results.sort(key=lambda item: item[1], reverse=True)
    return results
