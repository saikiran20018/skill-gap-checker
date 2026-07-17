"""
Core logic for the Skill Gap Checker.

extract_and_compare_skills() sends the resume text and JD text to Gemini in a
single request, asks it to extract a normalized list of skills from each,
then computes matched skills, missing skills, and match percentage locally.

If no GEMINI_API_KEY is configured, it automatically falls back to a local,
keyword-based extractor (COMMON_SKILLS below) so the app still works fully
offline / without any API key while you develop and test.
"""

import json
import re
import requests
from django.conf import settings

GEMINI_MODEL = "gemini-flash-latest"
GEMINI_API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
)

# Used only by the local fallback extractor (no API key required).
COMMON_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C#", "C++", "C", "Go", "Rust",
    "PHP", "Ruby", "Swift", "Kotlin", "R", "Scala",
    "Django", "Django REST Framework", "Flask", "FastAPI", "Spring", "Spring Boot",
    "React", "Angular", "Vue", "Redux", "Next.js", "Node.js", "Express",
    "HTML", "CSS", "Bootstrap", "Tailwind CSS", "Sass",
    "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Redis", "SQL", "NoSQL",
    "REST API", "GraphQL", "gRPC",
    "Git", "GitHub", "GitLab", "Docker", "Kubernetes", "CI/CD", "Jenkins",
    "AWS", "Azure", "GCP", "Terraform", "Linux",
    "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-learn",
    "Pandas", "NumPy", "Data Analysis", "NLP",
    "Figma", "UI/UX", "Wireframing", "Responsive Web Design",
    "Agile", "Scrum", "JIRA", "Jenkins", "Postman",
]


def _extract_skills_locally(text: str) -> list:
    """Fallback extractor: matches known skills as whole words/phrases in text."""
    found = []
    for skill in COMMON_SKILLS:
        pattern = r"(?<![\w.+#-])" + re.escape(skill) + r"(?![\w.+#-])"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)
    return found


def _build_prompt(resume_text: str, jd_text: str) -> str:
    return f"""You are a precise skill-extraction engine for a resume-vs-job-description comparison tool.

RESUME TEXT:
\"\"\"
{resume_text}
\"\"\"

JOB DESCRIPTION TEXT:
\"\"\"
{jd_text}
\"\"\"

Extract every distinct technical/professional skill, tool, language, framework, or
platform mentioned in each text (ignore soft skills, job titles, and company names).
Normalize casing/spelling (e.g. "ReactJS" -> "React", "node.js" -> "Node.js") and
de-duplicate entries.

Respond with ONLY a raw JSON object, no markdown fences, no preamble, in exactly
this shape:
{{"resumeSkills": ["Skill1", "Skill2"], "jdSkills": ["Skill1", "Skill2"]}}"""


def _call_gemini(prompt: str) -> str:
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to your .env file."
        )

    headers = {"content-type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 1000},
    }

    response = requests.post(
        f"{GEMINI_API_URL}?key={api_key}",
        headers=headers,
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        raise ValueError("Gemini returned no response candidates.")

    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts)
    return text.strip()


def _parse_skills_json(raw_text: str) -> dict:
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()
    return json.loads(cleaned)


def extract_and_compare_skills(resume_text: str, jd_text: str) -> dict:
    if settings.GEMINI_API_KEY:
        prompt = _build_prompt(resume_text, jd_text)
        raw_text = _call_gemini(prompt)
        parsed = _parse_skills_json(raw_text)
        resume_skills = parsed.get("resumeSkills", []) or []
        jd_skills = parsed.get("jdSkills", []) or []
    else:
        # No API key configured — use the local keyword-based fallback so the
        # app still works fully while you set up a key.
        resume_skills = _extract_skills_locally(resume_text)
        jd_skills = _extract_skills_locally(jd_text)

    resume_lookup = {s.lower().strip() for s in resume_skills}

    matched = [s for s in jd_skills if s.lower().strip() in resume_lookup]
    missing = [s for s in jd_skills if s.lower().strip() not in resume_lookup]

    match_percentage = (
        round((len(matched) / len(jd_skills)) * 100, 2) if jd_skills else 0
    )

    return {
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "match_percentage": match_percentage,
    }
