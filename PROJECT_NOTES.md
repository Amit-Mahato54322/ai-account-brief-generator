# Project Notes

## Problem Statement

GTM and developer-facing teams often collect account context from scattered notes, CRM snippets, website research, and discovery conversations. The information is useful, but it is usually inconsistent and hard to reuse.

AI Account Brief Generator converts that unstructured input into a consistent account brief with a company summary, possible pain points, technical discovery questions, suggested product angle, and follow-up email draft.

## Design Decisions

- Keep the app local-first and demo-ready.
- Use FastAPI for a small, clear backend API.
- Use SQLite for persistence without requiring an external database.
- Keep database access in `database.py` instead of mixing SQL into route handlers.
- Keep prompt construction in `prompt_templates.py` so the prompt contract is easy to review.
- Use Gemini as the generation provider through `GEMINI_API_KEY` in the backend `.env` file.
- Return explicit API errors when Gemini is not configured or cannot return a valid brief.
- Keep the React UI close to an internal productivity tool: dense, readable, and focused on the workflow.

## Prompt Design

The prompt asks Gemini for structured JSON that maps to exactly five saved brief sections:

1. Company Summary
2. Possible Pain Points
3. Technical Discovery Questions
4. Suggested Product Angle
5. Follow-Up Email Draft

The prompt also instructs the model to:

- Use only the supplied information.
- Avoid inventing facts, metrics, initiatives, tools, vendors, or timelines.
- Say what needs clarification when information is missing.
- Make the output practical for developer GTM or sales engineering teams.
- Keep the tone professional and practical.

The backend validates Gemini output before saving it. Pain points and discovery questions are requested as arrays, then normalized into readable text for the existing API response schema.

## Database Schema

```sql
CREATE TABLE accounts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  company_name TEXT NOT NULL,
  website TEXT,
  product_area TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE briefs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  account_id INTEGER,
  raw_notes TEXT NOT NULL,
  company_summary TEXT,
  pain_points TEXT,
  discovery_questions TEXT,
  product_angle TEXT,
  follow_up_email TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY(account_id) REFERENCES accounts(id)
);
```

## What I Learned

- A Gemini-only path makes configuration and model failures visible instead of silently saving placeholder content.
- Prompt output contracts should align with application schemas so generated content is easy to validate and persist.
- Small workflow tools still benefit from clean boundaries between API routes, persistence, prompt construction, and UI components.
- Local SQLite works well for lightweight portfolio projects where persistence matters but infrastructure should stay simple.

## Resume Bullet Suggestions

- Built an AI-assisted workflow tool that converts pasted company notes into structured account briefs with company summaries, pain points, discovery questions, and follow-up drafts.
- Implemented FastAPI endpoints for prompt processing, response validation, brief generation, and SQLite storage of accounts, inputs, and generated outputs.
- Developed a React interface with saved brief history, copy-ready output, editable sections, and Markdown export, turning unstructured research notes into reusable GTM briefs.
- Designed prompt templates that generate consistent 5-section outputs while instructing the model not to invent missing facts.
- Integrated Gemini generation with structured response validation and clear API errors when configuration or model calls fail.
