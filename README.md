# AI Account Brief Generator

A full-stack account brief workflow for turning company context, website details, product area, and raw notes into structured GTM briefs with Gemini. The app now includes FastAPI-owned JWT authentication and persists each user account's briefs in Supabase PostgreSQL through SQLAlchemy.

## Features

- Register and log in with email/password.
- Hash passwords with bcrypt/passlib.
- Authenticate protected API calls with JWT bearer tokens.
- Generate 5-section account briefs with Gemini.
- Save accounts and briefs to Supabase PostgreSQL.
- Show only the authenticated user's brief history.
- Reload a saved brief and export the current brief as Markdown.

## Demo Screenshots

### Login and Register

![Login and registration page](screenshots/login-register-page.png)

### Generated Account Brief

![Generated account brief demo](screenshots/brief-generated-demo.png)

### Markdown Export

![Markdown export demo](screenshots/markdown-export.png)

### API Endpoints

![FastAPI API endpoints](screenshots/api-endpoints.png)

## Tech Stack

- Frontend: React, Vite, plain CSS
- Backend: FastAPI, Pydantic, SQLAlchemy
- Database: Supabase PostgreSQL via `DATABASE_URL`
- Auth: FastAPI JWT auth with `python-jose`
- Password hashing: `passlib[bcrypt]`
- AI: Gemini API through `google-genai`

No Docker, Docker Compose, Supabase Auth, or local PostgreSQL setup is required.

## Project Structure

```text
backend/
  app/
    main.py
    database.py
    models.py
    schemas.py
    auth.py
    ai_service.py
    routes/
      auth_routes.py
      brief_routes.py
  requirements.txt
  .env.example

frontend/
  src/
    App.jsx
    api.js
    components/
    utils/
  .env.example
```

## Environment Variables

Create local env files from the examples. Do not commit real `.env` files, API keys, passwords, database URLs with real credentials, or JWT secrets.

Backend `backend/.env`:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql://postgres.mcncadmyfjstamiwirrn:YOUR_SUPABASE_DATABASE_PASSWORD@aws-1-us-west-2.pooler.supabase.com:6543/postgres?pgbouncer=true
JWT_SECRET_KEY=replace_with_a_long_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Frontend `frontend/.env`:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Supabase PostgreSQL Setup

1. Create a Supabase account.
2. Create a new Supabase project.
3. Go to the project dashboard and click Connect.
4. Copy the PostgreSQL pooler connection string.
5. Use the transaction pooler URL on port `6543` if Supabase provides it.
6. Replace the password placeholder with the real database password.
7. Add the final URL as `DATABASE_URL` in `backend/.env`.
8. Run the backend. SQLAlchemy creates the `users`, `accounts`, and `briefs` tables automatically on startup.

Keep the `?pgbouncer=true` pooler format if Supabase provides it. The backend uses `pool_pre_ping=True`, does not configure prepared statements, and removes the `pgbouncer` marker before handing the URL to `psycopg2` because it is not a libpq connection option.

## Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `backend/.env`, then run:

```bash
uvicorn app.main:app --reload
```

The backend runs at `http://127.0.0.1:8000`. API docs are available at `http://127.0.0.1:8000/docs`.

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The frontend runs at `http://localhost:5173`.

## API Endpoints

| Method | Endpoint | Auth | Purpose |
| --- | --- | --- | --- |
| `GET` | `/` | No | API status |
| `GET` | `/health` | No | Health check |
| `POST` | `/auth/register` | No | Create a user |
| `POST` | `/auth/login` | No | Return a JWT access token |
| `POST` | `/briefs/generate` | Bearer token | Generate and save a brief |
| `GET` | `/briefs` | Bearer token | List only the current user's briefs |
| `GET` | `/briefs/{brief_id}` | Bearer token | Load one owned brief |

## Auth Flow

1. Register with email and password.
2. Log in to receive an access token.
3. The frontend stores the token in `localStorage`.
4. Protected calls send `Authorization: Bearer <token>`.
5. Logout clears the token and returns to the login screen.

JWT payloads store the user id in `sub`. The backend rejects invalid tokens, missing users, duplicate emails, invalid credentials, and attempts to access another user's briefs.

## Markdown Export

The current brief exports as:

```text
# Account Brief: {company_name}

## Company Summary
...

## Pain Points
...

## Discovery Questions
...

## Product Angle
...

## Follow-Up Email
...
```

## Local Testing

Backend:

```bash
cd backend
source .venv/bin/activate
python -c "from app.main import app; print(app.title)"
uvicorn app.main:app --reload
```

Then open `/docs`, register a user, log in, authorize with the bearer token, and call protected brief endpoints.

Frontend:

```bash
cd frontend
npm install
npm run build
npm run dev
```

## Sample Test Notes

```text
Company Name: Acme Health
Website: https://acmehealth.example
Product Area: Developer platform, edge compute, and API security

Raw Notes:
Acme Health is scaling its patient portal and API traffic across multiple regions. The team is concerned about latency, bot traffic, and protecting sensitive user workflows. They are exploring serverless deployment options and want better performance without managing more infrastructure. They are comparing edge and cloud providers and need clearer deployment ownership across platform and security teams.
```

## Notes

- Supabase is used only as PostgreSQL hosting.
- Authentication is implemented in FastAPI, not Supabase Auth.
- The backend does not expose `GEMINI_API_KEY` to the frontend.
- Missing `DATABASE_URL`, missing `JWT_SECRET_KEY`, invalid login, duplicate email, missing/invalid token, brief-not-found, Gemini failures, and database failures return clear API errors.
