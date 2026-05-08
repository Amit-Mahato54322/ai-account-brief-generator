# AI Account Brief Generator

A lightweight AI-assisted workflow tool for turning messy pasted company research notes into structured account briefs for GTM, sales engineering, and developer tooling workflows.

This project is intentionally small and demo-ready: a FastAPI backend, SQLite persistence, a React/Vite frontend, mock AI generation by default, and optional real LLM support through `OPENAI_API_KEY`.

## AI Mode

The app works with mock AI by default and does not require an API key. To try the optional real LLM path, create `backend/.env` from `backend/.env.example` and set:

```bash
OPENAI_API_KEY=
```

If the key is missing, empty, or the LLM call fails, the backend automatically falls back to deterministic mock generation. Never commit `backend/.env`.

## Status

FastAPI, SQLite persistence, mock generation, optional LLM fallback, and the React frontend are in progress.

## Planned Structure

```text
backend/   FastAPI API, SQLite persistence, prompt and AI service code
frontend/  React + Vite app for brief generation, history, copy, and export
screenshots/ Placeholder for demo screenshots
```
