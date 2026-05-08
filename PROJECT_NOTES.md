# Project Notes

## Problem Statement

GTM and developer-facing teams often collect account context from scattered notes, web research, CRM snippets, and discovery calls. This app converts those raw notes into a consistent account brief that can be reused for outreach, internal preparation, and sales engineering handoffs.

## Initial Design Direction

- Keep the workflow simple: enter account context, generate a structured brief, save it, and reuse it.
- Use deterministic mock AI first so the app works without secrets or paid services.
- Add optional real LLM support later through `OPENAI_API_KEY` with automatic fallback to mock generation.
- Store generated briefs in SQLite for local demo persistence.

## Development Log

- Initialized project structure and documentation.
