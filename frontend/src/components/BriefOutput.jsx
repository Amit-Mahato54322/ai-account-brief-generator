import { useEffect, useState } from "react";
import { formatBriefMarkdown, slugifyBriefFilename } from "../utils/markdown.js";

const sections = [
  ["company_summary", "Company Summary"],
  ["pain_points", "Pain Points"],
  ["discovery_questions", "Discovery Questions"],
  ["product_angle", "Product Angle"],
  ["follow_up_email", "Follow-Up Email"],
];

function BriefOutput({ brief, onBriefChange }) {
  const [sectionsState, setSectionsState] = useState(getBriefSections(brief));
  const [copyStatus, setCopyStatus] = useState("");

  useEffect(() => {
    setSectionsState(getBriefSections(brief));
    setCopyStatus("");
  }, [brief]);

  function updateSection(key, value) {
    const nextSections = { ...sectionsState, [key]: value };
    setSectionsState(nextSections);
    onBriefChange({ ...brief, ...nextSections });
  }

  async function copyBrief() {
    const markdown = formatBriefMarkdown({ ...brief, ...sectionsState });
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
    const markdown = formatBriefMarkdown({ ...brief, ...sectionsState });
    const blob = new Blob([markdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${slugifyBriefFilename(brief.company_name)}-account-brief.md`;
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

export default BriefOutput;
