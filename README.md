# AI Account Brief Generator

A lightweight AI-assisted workflow tool that turns messy pasted company and account notes into structured GTM account briefs. The app is built as a polished internal productivity demo for developer GTM, sales engineering, and workflow automation use cases.

## Why I Built This

This project was designed for a Cloudflare Developer GTM Intern resume portfolio. It demonstrates how AI workflow automation can help GTM and developer-facing teams turn unstructured account research into reusable briefs, discovery questions, product positioning, and follow-up drafts.

The app uses the Gemini API to turn account notes into structured briefs. Configure `GEMINI_API_KEY` in the backend `.env` file before generating briefs.

## Features

- Generate a 5-section account brief from pasted notes.
- Save generated briefs locally in SQLite.
- View and reload recent briefs.
- Edit generated sections in the browser.
- Copy the full brief as Markdown.
- Export the brief as a `.md` file.
- Generate briefs with Gemini using the API key from the backend `.env` file.
- Return a clear API error if Gemini is not configured or the model call fails.

## Tech Stack

- Backend: Python, FastAPI, Pydantic, SQLite
- Frontend: React, Vite, CSS
- AI: Gemini API via `google-genai`
- Storage: local SQLite database
- Version control: Git with phase-based commits

## Architecture

```text
frontend/
  src/App.jsx                    Main workflow state
  src/api.js                     Backend API client
  src/components/AccountForm.jsx Account input and validation
  src/components/BriefOutput.jsx Editable brief, copy, Markdown export
  src/components/HistoryList.jsx Saved brief history

backend/
  app/main.py                    FastAPI app and route handlers
  app/schemas.py                 Pydantic request/response models
  app/database.py                SQLite setup and persistence helpers
  app/ai_service.py              Gemini generation and response validation
  app/prompt_templates.py        Prompt contract for structured JSON output
```

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Basic API status |
| `GET` | `/health` | Health check |
| `POST` | `/generate-brief` | Generate and save a structured account brief |
| `GET` | `/briefs` | Return saved brief history |
| `GET` | `/briefs/{brief_id}` | Return one saved brief |

## Local Setup

### Backend

```bash
cd ai-account-brief-generator/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`.

### Frontend

```bash
cd ai-account-brief-generator/frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

If the backend is running on a different URL, set `VITE_API_BASE_URL` before starting Vite.

## Environment Variables

Create a local backend environment file only if you want real LLM calls:

```bash
cd backend
cp .env.example .env
```

Then add:

```bash
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Do not commit `.env`. It is ignored by Git.

## Gemini Generation

The backend requires `GEMINI_API_KEY`. If the key is missing, the Gemini SDK is not installed, the API call fails, or Gemini returns an invalid brief shape, `/generate-brief` returns an error instead of saving mock data.

## Example Input

```text
Company Name: Acme Health
Website: https://acmehealth.example
Product Area: Developer platform, edge compute, and API security

Raw Notes:
Acme Health is scaling its patient portal and API traffic across multiple regions. The team is concerned about latency, bot traffic, and protecting sensitive user workflows. They are exploring serverless deployment options and want better performance without managing more infrastructure. They are also comparing different edge and cloud providers.
```

## Example Output

```text
Company Summary
Acme Health appears to be evaluating needs related to developer platform, edge compute, and API security...

Possible Pain Points
- Clarify which issues are highest priority and already budgeted.
- Notes suggest potential friction around the product area, but the specific business impact needs confirmation.

Technical Discovery Questions
- What triggered the current review?
- Which teams own evaluation, implementation, security review, and operations?

Suggested Product Angle
Position the product area around reducing operational complexity, improving developer speed, and supporting a clearer path from evaluation to production.

Follow-Up Email Draft
A concise follow-up email grounded in the supplied notes.
```

## Screenshots

Add demo screenshots to the `screenshots/` directory after running the app locally.

Suggested captures:

- Empty state
- Generated brief
- Recent briefs history
- Markdown export result

## Future Improvements

- Add automated backend tests with temporary SQLite databases.
- Add Playwright coverage for the full browser workflow.
- Add optional model selection and structured JSON schema enforcement for real LLM calls.
- Add search and filtering for saved briefs.
- Add import/export for local demo datasets.
- Add richer prompt controls for tone, persona, and product family.
