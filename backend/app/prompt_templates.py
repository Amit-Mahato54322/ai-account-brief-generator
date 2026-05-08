from textwrap import dedent


ACCOUNT_BRIEF_PROMPT_TEMPLATE = """
You are helping a developer GTM or sales engineering team prepare an account brief.

Use only the information provided below.
Do not invent facts, metrics, company initiatives, customer names, tools, vendors, or timelines.
If information is missing, say what needs to be clarified.
Make the output useful for a developer GTM or sales engineering team.
Keep the tone professional and practical.

Return exactly these five sections:
1. Company Summary
2. Possible Pain Points
3. Technical Discovery Questions
4. Suggested Product Angle
5. Follow-Up Email Draft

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
