import { useEffect, useState } from "react";

const sections = [
  ["company_summary", "Company Summary"],
  ["pain_points", "Possible Pain Points"],
  ["discovery_questions", "Technical Discovery Questions"],
  ["product_angle", "Suggested Product Angle"],
  ["follow_up_email", "Follow-Up Email Draft"],
];

function BriefOutput({ brief, onBriefChange }) {
  const [sectionsState, setSectionsState] = useState(brief.generated_sections);
  const [copyStatus, setCopyStatus] = useState("");

  useEffect(() => {
    setSectionsState(brief.generated_sections);
    setCopyStatus("");
  }, [brief]);

  function updateSection(key, value) {
    const nextSections = { ...sectionsState, [key]: value };
    setSectionsState(nextSections);
    onBriefChange({ ...brief, generated_sections: nextSections });
  }

  async function copyBrief() {
    const markdown = formatBriefMarkdown({ ...brief, generated_sections: sectionsState });
    try {
      await navigator.clipboard.writeText(markdown);
      setCopyStatus("Copied");
      window.setTimeout(() => setCopyStatus(""), 1800);
    } catch {
      setCopyStatus("Copy failed");
      window.setTimeout(() => setCopyStatus(""), 2200);
    }
  }

  function exportMarkdown() {
    const markdown = formatBriefMarkdown({ ...brief, generated_sections: sectionsState });
    const blob = new Blob([markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${slugify(brief.company_name)}-account-brief.md`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  return (
    <div className="brief-output">
      <div className="brief-toolbar">
        <div className="brief-title">
          <span>{brief.company_name}</span>
          {brief.product_area ? <small>{brief.product_area}</small> : null}
        </div>
        <div className="brief-actions">
          {copyStatus ? <span className="copy-status">{copyStatus}</span> : null}
          <button type="button" className="secondary-button" onClick={copyBrief}>
            Copy
          </button>
          <button type="button" className="secondary-button" onClick={exportMarkdown}>
            Export Markdown
          </button>
        </div>
      </div>

      <div className="brief-sections">
        {sections.map(([key, label]) => (
          <section className="brief-section" key={key}>
            <label>
              <span>{label}</span>
              <textarea
                value={sectionsState[key] || ""}
                onChange={(event) => updateSection(key, event.target.value)}
                rows={key === "follow_up_email" ? 9 : 5}
              />
            </label>
          </section>
        ))}
      </div>
    </div>
  );
}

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

function slugify(value) {
  return value
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "") || "account-brief";
}

export default BriefOutput;
