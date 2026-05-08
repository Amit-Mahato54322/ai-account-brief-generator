import json
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.prompt_templates import build_account_brief_prompt


BriefSections = dict[str, str]
logger = logging.getLogger(__name__)

SECTION_KEYS = [
    "company_summary",
    "pain_points",
    "discovery_questions",
    "product_angle",
    "follow_up_email",
]

SECTION_ALIASES = {
    "Company Summary": "company_summary",
    "Possible Pain Points": "pain_points",
    "Technical Discovery Questions": "discovery_questions",
    "Suggested Product Angle": "product_angle",
    "Follow-Up Email Draft": "follow_up_email",
}

DEFAULT_MODEL = "gpt-4o-mini"
ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_PATH)


def generate_mock_brief(
    company_name: str,
    website: str | None,
    product_area: str | None,
    raw_notes: str,
) -> BriefSections:
    clean_company = company_name.strip()
    clean_website = (website or "").strip()
    clean_product_area = (product_area or "the relevant product area").strip()
    clean_notes = raw_notes.strip()
    notes_preview = _preview(clean_notes)
    website_context = f" Its website is listed as {clean_website}." if clean_website else ""

    return {
        "company_summary": (
            f"{clean_company} appears to be evaluating needs related to "
            f"{clean_product_area}.{website_context} Based on the provided notes: "
            f"{notes_preview} This summary should be validated with the account team "
            "because no external facts were used."
        ),
        "pain_points": "\n".join(
            [
                "- Clarify which issues are highest priority and already budgeted.",
                f"- Notes suggest potential friction around {clean_product_area}, but the specific business impact needs confirmation.",
                "- Identify current tooling, ownership, and operational constraints before recommending a path.",
                "- Confirm whether performance, security, reliability, developer velocity, or infrastructure overhead is the primary driver.",
            ]
        ),
        "discovery_questions": "\n".join(
            [
                f"- What triggered the current review of {clean_product_area}?",
                "- Which teams own evaluation, implementation, security review, and ongoing operations?",
                "- What user workflows or developer workflows are most sensitive to latency, reliability, or security issues?",
                "- What solutions are currently in place, and where are they falling short?",
                "- What constraints should shape the recommendation: timeline, compliance, budget, integration effort, or staffing?",
            ]
        ),
        "product_angle": (
            f"Position {clean_product_area} around a practical workflow improvement for "
            f"{clean_company}: reduce operational complexity, improve developer speed, "
            "and create a clearer path from evaluation to production. Keep the first "
            "conversation focused on the confirmed problems in the notes, then map only "
            "the relevant capabilities to those needs."
        ),
        "follow_up_email": (
            f"Subject: Follow-up on {clean_company}'s {clean_product_area} priorities\n\n"
            f"Hi {{first_name}},\n\n"
            f"Based on the notes around {clean_company}'s current priorities, it sounds like "
            f"the team is exploring where {clean_product_area} could improve performance, "
            "security, developer velocity, or infrastructure overhead.\n\n"
            "A useful next step may be a short technical discovery conversation to confirm "
            "the most important workflows, current architecture, evaluation criteria, and "
            "any operational constraints before recommending a specific approach.\n\n"
            "Would it be helpful to compare the current workflow against a lightweight "
            "implementation path and identify the highest-impact opportunities?\n\n"
            "Best,\n"
            "{sender_name}"
        ),
    }


def generate_account_brief(
    company_name: str,
    website: str | None,
    product_area: str | None,
    raw_notes: str,
) -> BriefSections:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return generate_mock_brief(company_name, website, product_area, raw_notes)

    try:
        return generate_llm_brief(company_name, website, product_area, raw_notes, api_key)
    except Exception:
        logger.warning("LLM generation failed; using mock fallback.")
        return generate_mock_brief(company_name, website, product_area, raw_notes)


def generate_llm_brief(
    company_name: str,
    website: str | None,
    product_area: str | None,
    raw_notes: str,
    api_key: str,
) -> BriefSections:
    prompt = build_account_brief_prompt(company_name, website, product_area, raw_notes)
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You produce concise account briefs for developer GTM teams. "
                    "Return valid JSON only."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"{prompt}\n\n"
                    "Return a valid JSON object with exactly these snake_case keys: "
                    "company_summary, pain_points, discovery_questions, product_angle, "
                    "follow_up_email. Do not wrap the JSON in Markdown."
                ),
            },
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content or ""
    return _parse_llm_response(content)


def _preview(text: str, limit: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3].rstrip() + "..."


def _parse_llm_response(content: str) -> BriefSections:
    parsed = json.loads(_strip_code_fence(content))
    if not isinstance(parsed, dict):
        raise ValueError("LLM response was not a JSON object.")

    normalized = {}
    for key, value in parsed.items():
        target_key = SECTION_ALIASES.get(key, key)
        if target_key in SECTION_KEYS:
            normalized[target_key] = str(value).strip()

    missing = [key for key in SECTION_KEYS if not normalized.get(key)]
    if missing:
        raise ValueError(f"LLM response missing required sections: {', '.join(missing)}")

    return normalized


def _strip_code_fence(content: str) -> str:
    cleaned = content.strip()
    if not cleaned.startswith("```"):
        return cleaned

    lines = cleaned.splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()
