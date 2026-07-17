# Skill Gap Checker

Compares a candidate's resume against a job description, using Claude to
extract skills from both, then reports matched skills, missing skills, and
a match percentage.

## Stack

- **Backend:** Django + Django REST Framework
- **AI:** Google Gemini API — free tier, no credit card (server-side call, via `requests`)
- **Frontend:** HTML / CSS / vanilla JavaScript (no build step)
- **DB:** SQLite (only used for Django's default setup; no models required)

## How it works

1. User pastes resume text and job description text into two textareas.
2. On "Run analysis", the frontend POSTs both texts to `/api/analyze/`.
3. The Django view sends both texts to Gemini in a single request, asking it
   to extract a normalized, de-duplicated skill list from each.
4. The backend computes `matched_skills` (JD skills present in the resume),
   `missing_skills` (JD skills absent from the resume), and
   `match_percentage` = matched / total JD skills.
5. The frontend renders a match-percentage gauge and two chip lists.

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# then edit .env and add your GEMINI_API_KEY (free key: https://ai.google.dev)

# 4. Run migrations (creates the default sqlite db)
python manage.py migrate

# 5. Start the dev server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** in your browser.

## Project structure

```
skill_gap_checker/
├── manage.py
├── requirements.txt
├── .env.example
├── skillgap/            # Django project config
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── analyzer/             # Django app: the actual feature
│   ├── views.py          # HomeView (page) + AnalyzeSkillGapView (API)
│   ├── utils.py           # Claude API call + matching logic
│   ├── urls.py
│   └── apps.py
├── templates/
│   └── index.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## API

**POST** `/api/analyze/`

Request body:
```json
{
  "resume_text": "React\nJavaScript\nTypeScript\nRedux\nHTML\nCSS",
  "jd_text": "React\nTypeScript\nRedux\nAWS\nDocker"
}
```

Response:
```json
{
  "resume_skills": ["React", "JavaScript", "TypeScript", "Redux", "HTML", "CSS"],
  "jd_skills": ["React", "TypeScript", "Redux", "AWS", "Docker"],
  "matched_skills": ["React", "TypeScript", "Redux"],
  "missing_skills": ["AWS", "Docker"],
  "match_percentage": 60.0
}
```

## Notes / possible extensions

- Add a Django model (`SkillAnalysis`) to save each analysis to the DB and
  show a history page — good next step given your DRF experience.
- Add resume file upload (PDF/DOCX parsing) instead of pasting plain text.
- Add authentication so each user only sees their own analysis history.
