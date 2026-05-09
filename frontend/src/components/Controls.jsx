// Interactive control panel: company, model, prediction type, date pickers, run button
const COMPANIES = ['GOOGL', 'NVDA', 'AAPL', 'MSFT', 'AMZN'];
const MODELS = ['XGBoost'];

export default function Controls({ state, onChange, onRun, loading }) {
  const { company, model, predType, singleDate, startDate, endDate } = state;

  return (
    <section className="controls-panel">
      {/* Company selector */}
      <div className="control-group">
        <label className="control-label">Company</label>
        <select
          className="control-select"
          value={company}
          onChange={(e) => onChange('company', e.target.value)}
        >
          {COMPANIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </div>

      {/* Model selector */}
      <div className="control-group">
        <label className="control-label">Model</label>
        <select
          className="control-select"
          value={model}
          onChange={(e) => onChange('model', e.target.value)}
        >
          {MODELS.map((m) => (
            <option key={m} value={m}>{m}</option>
          ))}
        </select>
      </div>

      {/* Prediction type selector */}
      <div className="control-group">
        <label className="control-label">Prediction Type</label>
        <select
          className="control-select"
          value={predType}
          onChange={(e) => onChange('predType', e.target.value)}
        >
          <option value="single">Single Date</option>
          <option value="range">Date Range</option>
        </select>
      </div>

      {/* Date input(s) — conditional on prediction type */}
      {predType === 'single' ? (
        <div className="control-group">
          <label className="control-label">Date</label>
          <input
            type="date"
            className="control-input"
            value={singleDate}
            onChange={(e) => onChange('singleDate', e.target.value)}
          />
        </div>
      ) : (
        <>
          <div className="control-group">
            <label className="control-label">From</label>
            <input
              type="date"
              className="control-input"
              value={startDate}
              onChange={(e) => onChange('startDate', e.target.value)}
            />
          </div>
          <div className="control-group">
            <label className="control-label">To</label>
            <input
              type="date"
              className="control-input"
              value={endDate}
              onChange={(e) => onChange('endDate', e.target.value)}
            />
          </div>
        </>
      )}

      {/* Run button */}
      <button
        className="run-button"
        onClick={onRun}
        disabled={loading}
      >
        {loading ? 'Running…' : '▶ Run Prediction'}
      </button>
    </section>
  );
}
