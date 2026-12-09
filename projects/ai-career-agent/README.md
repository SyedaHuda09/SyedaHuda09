# AI Career Agent — Human-Approved Job Applications

An AI-assisted job-search workspace that parses a CV, discovers relevant vacancies, ranks them against a candidate profile, drafts tailored application materials, and prepares browser forms for **human review and approval**.

> **Safety by design:** This project never clicks a final Submit/Apply button. It can prepare an application and optionally fill supported form fields, then pauses for the candidate to review and submit manually. It does not bypass CAPTCHAs, logins, paywalls, or website restrictions.

## Features

- PDF/DOCX/TXT CV upload and text extraction.
- Skills and experience profile editing.
- Job discovery from the public Arbeitnow job board API, with manual job entry.
- Explainable matching using TF-IDF cosine similarity and skill overlap.
- Missing-skill and keyword analysis.
- Tailored cover-letter draft (template fallback; optional OpenAI generation).
- Application review queue and status tracker (SQLite).
- Optional Playwright form preparation that stops before submission.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

OpenAI is optional. To enable LLM-assisted drafting, set `OPENAI_API_KEY` in your environment or Streamlit secrets. Never commit secrets.

## Approval workflow

1. Upload your CV and verify the extracted profile.
2. Discover jobs or paste a job description and URL.
3. Review match score, matched skills, and missing keywords.
4. Generate a cover-letter draft and edit it.
5. Add the job to the review queue.
6. Review every field on the application page. If browser preparation is enabled, the agent may fill supported fields but **will not submit**.
7. You manually submit on the employer's website and update the tracker.

## Job discovery

The app uses the public Arbeitnow API as an initial source. Availability, coverage, and terms may change. You can also add jobs manually. This is not a guarantee of exhaustive job search coverage.

## Privacy

CVs and job data are processed locally by default and stored in a local SQLite database. If you enable OpenAI drafting, only the prompt content required for that draft is sent to OpenAI. Review provider policies before using real personal data. Do not upload sensitive information unnecessarily.

## Current limitations

- ATS websites differ; form filling is experimental and requires manual review.
- No automatic account creation, CAPTCHA solving, or final application submission.
- Job matching is a ranking aid, not a hiring decision or guarantee.
- The initial MVP uses lexical TF-IDF matching; semantic embeddings can be added later.

## Tech stack

Python, Streamlit, scikit-learn, pandas, PyMuPDF, python-docx, SQLite, optional OpenAI API, optional Playwright.

## Project structure

```
projects/ai-career-agent/
├── app.py
├── requirements.txt
├── .env.example
└── career_agent/
    ├── __init__.py
    ├── parser.py
    ├── discovery.py
    ├── matcher.py
    └── workflow.py
```

## Disclaimer

Use job-board data and browser automation only in accordance with the relevant website's terms and robots policies. Always verify job details and application content before submitting.
