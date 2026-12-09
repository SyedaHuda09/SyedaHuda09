import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", (text or "").lower()))

def match_job(cv_text: str, job: dict, skills: list[str] | None = None) -> dict:
    description = job.get("description", "")
    title = job.get("title", "")
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([cv_text or " ", title + " " + description])
        similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    except ValueError:
        similarity = 0.0
    cv_tokens, job_tokens = _tokens(cv_text), _tokens(title + " " + description)
    skill_list = skills or []
    matched = [s for s in skill_list if s.lower() in (title + " " + description).lower()]
    missing = [s for s in skill_list if s.lower() not in (cv_text or "").lower() and s.lower() in job_tokens]
    overlap = len(cv_tokens & job_tokens) / max(1, len(job_tokens))
    score = round(100 * min(1.0, 0.7 * similarity + 0.3 * overlap), 1)
    return {"score": score, "matched_skills": matched, "missing_keywords": sorted(job_tokens - cv_tokens)[:30]}
