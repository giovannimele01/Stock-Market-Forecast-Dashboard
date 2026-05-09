// Displays prediction output: single-date result or period metrics + top features
export default function PredictionResults({ result, features, predType, error }) {
  if (error) {
    return (
      <div className="results-card error-card">
        <p className="error-text">{error}</p>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="results-card empty-card">
        <p className="empty-text">Run a prediction to see results here.</p>
      </div>
    );
  }

  return (
    <div className="results-card">
      {predType === 'single' ? (
        <SingleResult result={result} />
      ) : (
        <PeriodResult result={result} />
      )}

      {features && (
        <div className="features-section">
          <h3 className="subsection-title">Top Influential Features</h3>
          <div className="features-list">
            {features.map((f, i) => (
              <span key={f} className="feature-badge">
                {i + 1}. {f}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function SingleResult({ result }) {
  const isUp = result.predicted_class === 'Up';
  const correct = result.predicted_class === result.true_class;

  return (
    <div className="single-result">
      <h2 className="section-title">Prediction · {result.prediction_date}</h2>
      <div className="result-grid">
        <div className="result-item">
          <span className="result-label">Predicted</span>
          <span className={`result-value direction ${isUp ? 'up' : 'down'}`}>
            {isUp ? '▲' : '▼'} {result.predicted_class}
          </span>
        </div>
        <div className="result-item">
          <span className="result-label">Confidence</span>
          <span className="result-value">{(result.predicted_prob * 100).toFixed(1)}%</span>
        </div>
        <div className="result-item">
          <span className="result-label">Actual</span>
          <span className={`result-value direction ${result.true_class === 'Up' ? 'up' : 'down'}`}>
            {result.true_class === 'Up' ? '▲' : '▼'} {result.true_class}
          </span>
        </div>
        <div className="result-item">
          <span className="result-label">Outcome</span>
          <span className={`result-value ${correct ? 'correct' : 'wrong'}`}>
            {correct ? '✓ Correct' : '✗ Wrong'}
          </span>
        </div>
      </div>
    </div>
  );
}

function PeriodResult({ result }) {
  // confusion matrix layout: [[TN, FP], [FN, TP]]
  const cm = result.confusion_matrix;
  const [[tn, fp], [fn, tp]] = cm;

  return (
    <div className="period-result">
      <h2 className="section-title">
        Period Results · {result.starting_date} → {result.ending_date}
      </h2>
      <div className="period-grid">
        {/* F1 score */}
        <div className="metric-card">
          <span className="metric-label">F1 Score</span>
          <span className="metric-value">{result.f1_score.toFixed(3)}</span>
        </div>

        {/* Confusion matrix */}
        <div className="cm-wrapper">
          <p className="cm-title">Confusion Matrix</p>
          <table className="cm-table">
            <thead>
              <tr>
                <th></th>
                <th>Pred Down</th>
                <th>Pred Up</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="cm-row-label">Actual Down</td>
                <td className="cm-cell correct">{tn}</td>
                <td className="cm-cell wrong">{fp}</td>
              </tr>
              <tr>
                <td className="cm-row-label">Actual Up</td>
                <td className="cm-cell wrong">{fn}</td>
                <td className="cm-cell correct">{tp}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
