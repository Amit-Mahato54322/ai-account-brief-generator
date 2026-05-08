export function formatBriefMarkdown(brief) {
  return `# Account Brief: ${brief.company_name}

## Company Summary
${brief.generated_sections.company_summary}

## Possible Pain Points
${brief.generated_sections.pain_points}

## Technical Discovery Questions
${brief.generated_sections.discovery_questions}

## Suggested Product Angle
${brief.generated_sections.product_angle}

## Follow-Up Email Draft
${brief.generated_sections.follow_up_email}
`;
}

export function slugifyBriefFilename(companyName) {
  return (
    companyName
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "") || "account-brief"
  );
}
