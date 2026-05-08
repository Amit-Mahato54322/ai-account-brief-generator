function HistoryList({ briefs, selectedId, isLoading, error, onSelect }) {
  if (isLoading) {
    return (
      <div className="history-state">
        <span>Loading briefs...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="history-state error">
        <span>{error}</span>
      </div>
    );
  }

  if (briefs.length === 0) {
    return (
      <div className="history-state">
        <span>No saved briefs yet</span>
      </div>
    );
  }

  return (
    <div className="history-list">
      {briefs.map((brief) => (
        <button
          type="button"
          className={`history-item ${selectedId === brief.id ? "active" : ""}`}
          key={brief.id}
          onClick={() => onSelect(brief.id)}
        >
          <span className="history-company">{brief.company_name}</span>
          <span className="history-meta">
            {brief.product_area || "Product area not provided"}
          </span>
          <span className="history-date">{formatDate(brief.created_at)}</span>
          {brief.company_summary ? (
            <span className="history-preview">{brief.company_summary}</span>
          ) : null}
        </button>
      ))}
    </div>
  );
}

function formatDate(value) {
  if (!value) {
    return "";
  }

  const normalized = value.includes("T") ? value : value.replace(" ", "T");
  const date = new Date(normalized);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(date);
}

export default HistoryList;
