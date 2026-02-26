# ClinicOps AI (Flask)

A lightweight AI copilot for day-to-day clinic workflows:
- **SOAP note drafts** from rough notes or transcripts
- **Patient-friendly after-visit summaries**
- **Referral letters**
- **Coding suggestions** (ICD-10 / CPT, and optional Sweden hint)
- **Lab result explanations** (clinician + patient versions)
- **Patient portal reply drafts**

> Safety: this app drafts content only. Clinicians must verify everything before use.

## Tech stack
- Python + Flask
- OpenAI API (chat.completions)
- ReportLab PDF export
- Simple HTML/CSS dashboard

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export OPENAI_API_KEY="..."
export OPENAI_MODEL="gpt-4.1-mini"   # optional
export FLASK_SECRET_KEY="change-me"  # recommended
# optional: simple password gate
# export ACCESS_PASSWORD="demo"

python app.py
```

Open http://localhost:8080

## Deploy
Works on Railway/Render/Heroku-style platforms. Set:
- `OPENAI_API_KEY`
- `OPENAI_MODEL` (optional)
- `FLASK_SECRET_KEY`
- `ACCESS_PASSWORD` (optional)

## Next steps (for an AI SWE interview)
If you want this to better match a production clinician workflow:
- Add **FHIR** integrations (patient, encounter, observation) and audit logging
- Add async **data pipelines** for transcription → summarization → coding
- Add a TypeScript/React frontend and expose Flask as JSON APIs
- Containerize and deploy on Kubernetes with HPA, secrets management, and observability


## Deploy to Railway (no database)

1. Push this repo to GitHub.
2. In Railway: **New Project → Deploy from GitHub Repo**.
3. Set environment variables:
   - `OPENAI_API_KEY` (required)
   - `OPENAI_MODEL` (optional, e.g. `gpt-4.1-mini`)
   - `FLASK_SECRET_KEY` (recommended)
   - `ACCESS_PASSWORD` (optional)
4. Deploy.

Health check endpoint: `GET /healthz`
