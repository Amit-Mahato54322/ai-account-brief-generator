# AI Account Brief Generator

A lightweight AI-assisted workflow tool that turns messy pasted company and account notes into structured GTM account briefs. The app is built as a polished internal productivity demo for developer GTM, sales engineering, and workflow automation use cases.

## Why I Built This

This project was designed for a Cloudflare Developer GTM Intern resume portfolio. It demonstrates how AI workflow automation can help GTM and developer-facing teams turn unstructured account research into reusable briefs, discovery questions, product positioning, and follow-up drafts.

The app works without secrets by default using a deterministic mock AI generator. Optional OpenAI-compatible LLM support can be enabled later with `OPENAI_API_KEY`.

## Features

- Generate a 5-section account brief from pasted notes.
- Save generated briefs locally in SQLite.
- View and reload recent briefs.
- Edit generated sections in the browser.
- Copy the full brief as Markdown.
- Export the brief as a `.md` file.
- Run fully with mock AI if no API key is configured.
- Fall back to mock AI if the real LLM call fails.

## Tech Stack

- Backend: Python, FastAPI, Pydantic, SQLite
- Frontend: React, Vite, CSS
- AI: deterministic mock generator plus optional OpenAI-compatible API call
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
  app/ai_service.py              Mock and optional real LLM generation
  app/prompt_templates.py        Prompt contract for consistent sections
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
OPENAI_API_KEY=your_api_key_here
```

Do not commit `.env`. It is ignored by Git.

## Mock AI vs Real AI

Mock AI is the default. If `OPENAI_API_KEY` is missing or empty, the backend returns a deterministic, grounded brief using the supplied company name, website, product area, and notes.

If `OPENAI_API_KEY` is present, the backend tries an OpenAI-compatible chat completion request. If the call fails or the response cannot be parsed, the backend logs a safe warning and falls back to the mock generator.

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
