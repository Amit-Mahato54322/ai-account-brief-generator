import { useCallback, useEffect, useState } from "react";
import { getBriefById, getBriefs } from "./api.js";
import AccountForm from "./components/AccountForm.jsx";
import BriefOutput from "./components/BriefOutput.jsx";
import HistoryList from "./components/HistoryList.jsx";

function App() {
  const [currentBrief, setCurrentBrief] = useState(null);
  const [briefs, setBriefs] = useState([]);
  const [historyError, setHistoryError] = useState("");
  const [isHistoryLoading, setIsHistoryLoading] = useState(true);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSelectingBrief, setIsSelectingBrief] = useState(false);

  const loadHistory = useCallback(async () => {
    setHistoryError("");
    try {
      const savedBriefs = await getBriefs();
      setBriefs(savedBriefs);
    } catch {
      setHistoryError("Brief history is unavailable.");
    } finally {
      setIsHistoryLoading(false);
    }
  }, []);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  function handleGenerated(brief) {
    setCurrentBrief(brief);
    loadHistory();
  }

  async function handleSelectBrief(id) {
    setHistoryError("");
    setIsSelectingBrief(true);
    try {
      const brief = await getBriefById(id);
      setCurrentBrief(brief);
    } catch {
      setHistoryError("Selected brief could not be loaded.");
    } finally {
      setIsSelectingBrief(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">Internal GTM Workflow</p>
          <h1>AI Account Brief Generator</h1>
          <p className="subtitle">Turn messy account notes into structured GTM briefs</p>
        </div>
      </header>

      <div className="content-grid">
        <main className="workspace-grid">
          <section className="panel account-panel">
            <div className="panel-heading">
              <h2>Account Context</h2>
            </div>
            <AccountForm
              onGenerated={handleGenerated}
              onGenerationStateChange={setIsGenerating}
            />
          </section>

          <section className="panel brief-panel">
            <div className="panel-heading">
              <h2>Generated Brief</h2>
            </div>
            {isGenerating || isSelectingBrief ? (
              <div className="placeholder-block">
                <span>{isGenerating ? "Generating brief..." : "Loading brief..."}</span>
              </div>
            ) : currentBrief ? (
              <BriefOutput brief={currentBrief} onBriefChange={setCurrentBrief} />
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
          <HistoryList
            briefs={briefs}
            selectedId={currentBrief?.id}
            isLoading={isHistoryLoading}
            error={historyError}
            onSelect={handleSelectBrief}
          />
        </aside>
      </div>
    </div>
  );
}

export default App;
