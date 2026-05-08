export function formatBriefMarkdown(brief) {
  const sections = getBriefSections(brief);

  return `# Account Brief: ${brief.company_name}

## Company Summary
${sections.company_summary}

## Pain Points
${sections.pain_points}

## Discovery Questions
${sections.discovery_questions}

## Product Angle
${sections.product_angle}

## Follow-Up Email
${sections.follow_up_email}
`;
}

function getBriefSections(brief) {
  return {
    company_summary: brief.company_summary || brief.generated_sections?.company_summary || "",
    pain_points: brief.pain_points || brief.generated_sections?.pain_points || "",
    discovery_questions:
      brief.discovery_questions || brief.generated_sections?.discovery_questions || "",
    product_angle: brief.product_angle || brief.generated_sections?.product_angle || "",
    follow_up_email: brief.follow_up_email || brief.generated_sections?.follow_up_email || "",
  };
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
