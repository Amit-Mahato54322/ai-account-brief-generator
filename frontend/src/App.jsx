import { useState } from "react";
import AccountForm from "./components/AccountForm.jsx";

const sectionLabels = [
  ["company_summary", "Company Summary"],
  ["pain_points", "Possible Pain Points"],
  ["discovery_questions", "Technical Discovery Questions"],
  ["product_angle", "Suggested Product Angle"],
  ["follow_up_email", "Follow-Up Email Draft"],
];

function App() {
  const [currentBrief, setCurrentBrief] = useState(null);

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">Internal GTM Workflow</p>
          <h1>AI Account Brief Generator</h1>
          <p className="subtitle">Turn messy account notes into structured GTM briefs</p>
        </div>
      </header>

      <main className="workspace-grid">
        <section className="panel">
          <div className="panel-heading">
            <h2>Account Context</h2>
          </div>
          <AccountForm onGenerated={setCurrentBrief} />
        </section>

        <section className="panel">
          <div className="panel-heading">
            <h2>Generated Brief</h2>
          </div>
          {currentBrief ? (
            <div className="brief-preview">
              <div className="brief-title">
                <span>{currentBrief.company_name}</span>
                {currentBrief.product_area ? <small>{currentBrief.product_area}</small> : null}
              </div>
              {sectionLabels.map(([key, label]) => (
                <section className="brief-section" key={key}>
                  <h3>{label}</h3>
                  <p>{currentBrief.generated_sections[key]}</p>
                </section>
              ))}
            </div>
          ) : (
            <div className="placeholder-block">
              <span>No brief generated yet</span>
            </div>
          )}
        </section>
      </main>

      <aside className="panel history-panel">
        <div className="panel-heading">
          <h2>Recent Briefs</h2>
        </div>
        <div className="placeholder-block compact">
          <span>No saved briefs yet</span>
        </div>
      </aside>
    </div>
  );
}

export default App;
