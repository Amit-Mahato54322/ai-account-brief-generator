import { useCallback, useEffect, useState } from "react";
import { getBriefById, getBriefs } from "./api.js";
import AccountForm from "./components/AccountForm.jsx";
import AuthPanel from "./components/AuthPanel.jsx";
import BriefOutput from "./components/BriefOutput.jsx";
import HistoryList from "./components/HistoryList.jsx";

const TOKEN_STORAGE_KEY = "ai_account_brief_token";

function App() {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_STORAGE_KEY) || "");
  const [currentBrief, setCurrentBrief] = useState(null);
  const [briefs, setBriefs] = useState([]);
  const [historyError, setHistoryError] = useState("");
  const [isHistoryLoading, setIsHistoryLoading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSelectingBrief, setIsSelectingBrief] = useState(false);

  const loadHistory = useCallback(async () => {
    if (!token) {
      setBriefs([]);
      setIsHistoryLoading(false);
      return;
    }

    setHistoryError("");
    setIsHistoryLoading(true);
    try {
      const savedBriefs = await getBriefs(token);
      setBriefs(savedBriefs);
    } catch (error) {
      setHistoryError(error.message || "Brief history is unavailable.");
    } finally {
      setIsHistoryLoading(false);
    }
  }, [token]);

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
      const brief = await getBriefById(id, token);
      setCurrentBrief(brief);
    } catch (error) {
      setHistoryError(error.message || "Selected brief could not be loaded.");
    } finally {
      setIsSelectingBrief(false);
    }
  }

  function handleAuthenticated(accessToken) {
    localStorage.setItem(TOKEN_STORAGE_KEY, accessToken);
    setToken(accessToken);
    setCurrentBrief(null);
    setBriefs([]);
    setHistoryError("");
  }

  function handleLogout() {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken("");
    setCurrentBrief(null);
    setBriefs([]);
    setHistoryError("");
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">Internal GTM Workflow</p>
          <h1>AI Account Brief Generator</h1>
          <p className="subtitle">Turn messy account notes into structured GTM briefs</p>
        </div>
        {token ? (
          <button type="button" className="secondary-button logout-button" onClick={handleLogout}>
            Logout
          </button>
        ) : null}
      </header>

      {!token ? (
        <AuthPanel onAuthenticated={handleAuthenticated} />
      ) : (
        <div className="content-grid">
          <main className="workspace-grid">
            <section className="panel account-panel">
              <div className="panel-heading">
                <h2>Account Context</h2>
              </div>
              <AccountForm
                token={token}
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
      )}
    </div>
  );
}

export default App;
