import json
import os
import re
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

try:
    from google import genai
    from google.genai import errors
    from google.genai import types
except ImportError:
    errors = None
    genai = None
    types = None

from app.prompt_templates import build_account_brief_prompt
from app.schemas import BriefSummary

load_dotenv()

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
SECTION_KEYS = tuple(BriefSummary.model_fields)
_client: Any = None


class GeminiBriefPayload(BaseModel):
    company_summary: str
    pain_points: list[str] = Field(..., min_length=3, max_length=5)
    discovery_questions: list[str] = Field(..., min_length=5, max_length=5)
    product_angle: str
    follow_up_email: str


class BriefGenerationError(RuntimeError):
    """Raised when Gemini cannot produce a valid account brief."""


def generate_account_brief(
    company_name: str,
    website: str | None,
    product_area: str | None,
    raw_notes: str
) -> dict[str, str]:
    prompt = build_account_brief_prompt(company_name, website, product_area, raw_notes)

    try:
        response = _get_client().models.generate_content(
            model=_get_model_name(),
            contents=prompt,
            config=_get_generation_config(),
        )
    except BriefGenerationError:
        raise
    except Exception as exc:
        api_error_message = _format_gemini_api_error(exc)
        if api_error_message:
            raise BriefGenerationError(api_error_message) from exc
        raise BriefGenerationError(
            "Gemini API request failed. Check GEMINI_API_KEY, network access, and model availability."
        ) from exc

    text = response.text or ""

    return parse_gemini_response(text)


def _format_gemini_api_error(exc: Exception) -> str | None:
    if errors is None or not isinstance(exc, errors.APIError):
        return None

    status_code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    status = getattr(exc, "status", None)
    message = getattr(exc, "message", None)
    if not message:
        message = str(exc).splitlines()[0]

    details = " ".join(str(part) for part in (status_code, status) if part)
    if details:
        return f"Gemini API request failed ({details}): {message}"
    return f"Gemini API request failed: {message}"


def _get_client() -> Any:
    if genai is None:
        raise BriefGenerationError("google-genai is not installed. Run pip install -r requirements.txt.")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise BriefGenerationError("GEMINI_API_KEY is missing. Add it to your backend .env file.")

    global _client
    if _client is None:
        _client = genai.Client(api_key=api_key)
    return _client


def _get_model_name() -> str:
    return os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL


def _get_generation_config() -> Any:
    if types is None:
        return None

    return types.GenerateContentConfig(
        temperature=0.2,
        response_mime_type="application/json",
        response_schema=GeminiBriefPayload,
    )


def parse_gemini_response(text: str) -> dict[str, str]:
    stripped = text.strip()
    if not stripped:
        raise BriefGenerationError("Gemini returned an empty response.")

    json_data = _load_json_object(stripped)
    if json_data is not None:
        return _validate_sections(json_data)

    return _validate_sections(_parse_marker_response(stripped))


def _load_json_object(text: str) -> dict[str, Any] | None:
    candidate = _strip_markdown_fence(text)
    try:
        data = json.loads(candidate)
    except json.JSONDecodeError:
        start = candidate.find("{")
        end = candidate.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None

        try:
            data = json.loads(candidate[start : end + 1])
        except json.JSONDecodeError as exc:
            raise BriefGenerationError("Gemini returned invalid JSON.") from exc

    if not isinstance(data, dict):
        raise BriefGenerationError("Gemini returned JSON that was not an object.")
    return data


def _strip_markdown_fence(text: str) -> str:
    lines = text.strip().splitlines()
    if len(lines) >= 2 and lines[0].strip().startswith("```") and lines[-1].strip() == "```":
        return "\n".join(lines[1:-1]).strip()
    return text


def _parse_marker_response(text: str) -> dict[str, str]:
    sections = {
        "company_summary": "",
        "pain_points": "",
        "discovery_questions": "",
        "product_angle": "",
        "follow_up_email": "",
    }

    markers = {
        "COMPANY_SUMMARY:": "company_summary",
        "PAIN_POINTS:": "pain_points",
        "DISCOVERY_QUESTIONS:": "discovery_questions",
        "PRODUCT_ANGLE:": "product_angle",
        "FOLLOW_UP_EMAIL:": "follow_up_email",
    }

    current_key = None

    for line in text.splitlines():
        stripped = line.strip()

        if stripped in markers:
            current_key = markers[stripped]
            continue

        if current_key:
            sections[current_key] += line + "\n"

    return {key: value.strip() for key, value in sections.items()}


def _validate_sections(data: dict[str, Any]) -> dict[str, str]:
    if isinstance(data.get("pain_points"), list) or isinstance(data.get("discovery_questions"), list):
        return _validate_payload_sections(data)

    return _validate_string_sections(data)


def _validate_payload_sections(data: dict[str, Any]) -> dict[str, str]:
    try:
        brief = GeminiBriefPayload.model_validate(data)
    except ValidationError as exc:
        raise BriefGenerationError("Gemini returned a response that did not match the brief schema.") from exc

    sections = {
        "company_summary": brief.company_summary.strip(),
        "pain_points": _format_bullets(brief.pain_points),
        "discovery_questions": _format_numbered_list(brief.discovery_questions),
        "product_angle": brief.product_angle.strip(),
        "follow_up_email": brief.follow_up_email.strip(),
    }
    return _ensure_non_empty_sections(sections)


def _validate_string_sections(data: dict[str, Any]) -> dict[str, str]:
    try:
        brief = BriefSummary.model_validate(data)
    except ValidationError as exc:
        raise BriefGenerationError("Gemini returned a response that did not match the brief schema.") from exc

    sections = {key: getattr(brief, key).strip() for key in SECTION_KEYS}
    return _ensure_non_empty_sections(sections)


def _ensure_non_empty_sections(sections: dict[str, str]) -> dict[str, str]:
    empty_sections = [key for key, value in sections.items() if not value]
    if empty_sections:
        raise BriefGenerationError(
            f"Gemini returned empty brief section(s): {', '.join(empty_sections)}."
        )

    return sections


def _format_bullets(items: list[str]) -> str:
    return "\n".join(f"- {_strip_list_marker(item)}" for item in items if item.strip())


def _format_numbered_list(items: list[str]) -> str:
    return "\n".join(
        f"{index}. {_strip_list_marker(item)}"
        for index, item in enumerate(items, start=1)
        if item.strip()
    )


def _strip_list_marker(value: str) -> str:
    return re.sub(r"^(\s*[-*]\s+|\s*\d+[.)]\s+)", "", value.strip())
