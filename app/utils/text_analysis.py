"""
text_analysis.py

Local, rule-based analysis — no API calls needed.
Runs keyword matching and skill detection against a predefined skills list.

Why rule-based AND an LLM?
  Rules are fast, offline, and always consistent.
  The LLM adds qualitative depth on top of these concrete numbers.
"""

import re


# Skills we scan for explicitly. Plain list — easy to extend.
KNOWN_SKILLS = [
    "python", "java", "javascript", "typescript", "react", "node", "nodejs",
    "sql", "postgresql", "mysql", "mongodb", "docker", "kubernetes", "aws",
    "gcp", "azure", "git", "linux", "fastapi", "flask", "django", "spring",
    "machine learning", "deep learning", "tensorflow", "pytorch", "scikit",
    "pandas", "numpy", "data analysis", "rest", "api", "ci/cd", "devops",
    "html", "css", "c++", "golang", "rust", "redis", "kafka", "spark",
]

# Common words that add noise to keyword matching — filter these out.
STOP_WORDS = {
    "this", "that", "with", "from", "your", "have", "will", "what", "when",
    "where", "which", "they", "there", "their", "about", "would", "could",
    "should", "some", "these", "those", "must", "also", "been", "were",
    "more", "years", "experience", "work", "looking", "role", "good", "team",
    "skills", "using", "used", "able", "like", "make", "need", "into",
}


def _extract_words(text: str) -> set:
    """Extract meaningful words (4+ chars, not stop words) from text."""
    words = set(re.findall(r"\b[a-z]{4,}\b", text.lower()))
    return words - STOP_WORDS


def _detect_skills(text: str) -> set:
    """Return which skills from KNOWN_SKILLS appear anywhere in the text."""
    text_lower = text.lower()
    return {skill for skill in KNOWN_SKILLS if skill in text_lower}


def calculate_keyword_match(resume_text: str, job_description: str) -> tuple:
    """
    Calculate what % of the JD's keywords appear in the resume.

    Returns:
        (score: float 0-100, missing_keywords: sorted list of strings)
    """
    jd_words     = _extract_words(job_description)
    resume_words = _extract_words(resume_text)

    if not jd_words:
        return 0.0, []

    overlap = jd_words & resume_words
    score   = round((len(overlap) / len(jd_words)) * 100, 1)
    missing = sorted(jd_words - resume_words)

    return min(score, 100.0), missing


def get_skill_gap(resume_text: str, job_description: str) -> dict:
    """
    Compare which required skills the candidate already has vs what's missing.

    Returns:
        Dict with matched_skills, missing_skills, required_skills, candidate_skills.
    """
    required  = _detect_skills(job_description)
    candidate = _detect_skills(resume_text)

    return {
        "required_skills":  sorted(required),
        "candidate_skills": sorted(candidate),
        "matched_skills":   sorted(required & candidate),
        "missing_skills":   sorted(required - candidate),
    }
