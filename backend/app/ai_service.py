from app.prompt_templates import build_account_brief_prompt


BriefSections = dict[str, str]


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
            "{{sender_name}}"
        ),
    }


def generate_account_brief(
    company_name: str,
    website: str | None,
    product_area: str | None,
    raw_notes: str,
) -> BriefSections:
    # Building the prompt here keeps the mock and future real LLM path aligned.
    build_account_brief_prompt(company_name, website, product_area, raw_notes)
    return generate_mock_brief(company_name, website, product_area, raw_notes)


def _preview(text: str, limit: int = 260) -> str:
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3].rstrip() + "..."
