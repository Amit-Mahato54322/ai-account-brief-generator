from textwrap import dedent


ACCOUNT_BRIEF_PROMPT_TEMPLATE = """
You are helping a developer GTM or sales engineering team prepare an account brief.

Use only the information provided below.
Do not invent facts, metrics, company initiatives, customer names, tools, vendors, or timelines.
If information is missing, say what needs to be clarified.
Make the output useful for a developer GTM or sales engineering team.
Keep the tone professional and practical.

Return only valid JSON. Do not wrap it in Markdown fences.
Use exactly these keys:
- company_summary: string with 3-4 sentences explaining what the company does and what context matters.
- pain_points: array of 3-5 strings based only on the supplied notes. Do not include bullet markers in the strings.
- discovery_questions: array of exactly 5 strings. Do not include numbering in the strings.
- product_angle: string with a practical positioning angle for developer platform, edge compute, security, performance, or AI tooling where supported by the notes.
- follow_up_email: string with a subject line, greeting, short body, call to action, and signoff separated by newline characters.

Company Name: {company_name}
Website: {website}
Product Area: {product_area}

Raw Research Notes:
{raw_notes}
"""


def build_account_brief_prompt(
    company_name: str,
    website: str | None,
    product_area: str | None,
    raw_notes: str,
) -> str:
    return dedent(ACCOUNT_BRIEF_PROMPT_TEMPLATE).strip().format(
        company_name=company_name.strip(),
        website=(website or "Not provided").strip(),
        product_area=(product_area or "Not provided").strip(),
        raw_notes=raw_notes.strip(),
    )
