import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = genai.Client(api_key=api_key)


def generate_account_brief(
    company_name: str,
    website: str,
    product_area: str,
    raw_notes: str
) -> dict:
    prompt = f"""
You are helping a developer go-to-market team prepare an account research brief.

Use ONLY the information provided below. Do not invent facts. If something is missing, say what needs to be clarified.

Company Name:
{company_name}

Website:
{website}

Product Area:
{product_area}

Raw Account Notes:
{raw_notes}

Return the response in this exact format:

COMPANY_SUMMARY:
Write 3-4 sentences explaining what the company does and what context matters.

PAIN_POINTS:
List 3-5 likely technical or business pain points based only on the notes.

DISCOVERY_QUESTIONS:
Write 5 useful technical discovery questions.

PRODUCT_ANGLE:
Explain how a developer platform, edge compute, security, performance, or AI tooling could be positioned.

FOLLOW_UP_EMAIL:
Write a short professional follow-up email based on the notes.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    text = response.text or ""

    return parse_gemini_response(text)


def parse_gemini_response(text: str) -> dict:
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