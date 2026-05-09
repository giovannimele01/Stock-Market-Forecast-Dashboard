// Root component: holds all application state and orchestrates data fetching
import { useState, useEffect } from 'react';
import Header from './components/Header';
import Controls from './components/Controls';
import StockChart from './components/StockChart';
import PredictionResults from './components/PredictionResults';
import {
  fetchStockHistory,
  fetchForecast,
  fetchForecastPeriod,
  fetchInfluentialFeatures,
} from './api';
import './App.css';

const INITIAL_CONTROLS = {
  company: 'GOOGL',
  model: 'XGBoost',
  predType: 'single',
  singleDate: '2023-01-03',
  startDate: '2023-01-03',
  endDate: '2023-06-30',
};

export default function App() {
  const [controls, setControls] = useState(INITIAL_CONTROLS);
  const [chartType, setChartType] = useState('line');

  const [chartData, setChartData] = useState([]);
  const [chartLoading, setChartLoading] = useState(false);
  const [chartError, setChartError] = useState(null);

  const [predResult, setPredResult] = useState(null);
  const [features, setFeatures] = useState(null);
  const [predLoading, setPredLoading] = useState(false);
  const [predError, setPredError] = useState(null);

  // Re-fetch chart data whenever the selected company changes
  useEffect(() => {
    setChartData([]);
    setChartError(null);
    setChartLoading(true);

    fetchStockHistory(controls.company)
      .then((res) => setChartData(res.data))
      .catch(() => setChartError('Failed to load price history.'))
      .finally(() => setChartLoading(false));
  }, [controls.company]);

  // Update a single control field
  function handleChange(field, value) {
    setControls((prev) => ({ ...prev, [field]: value }));
    // Clear results when company or prediction type changes to avoid showing stale data
    if (field === 'company' || field === 'predType') {
      setPredResult(null);
      setFeatures(null);
      setPredError(null);
    }
  }

  // Trigger prediction + fetch top features in parallel
  async function handleRun() {
    setPredLoading(true);
    setPredResult(null);
    setPredError(null);
    setFeatures(null);

    try {
      const predPromise =
        controls.predType === 'single'
          ? fetchForecast(controls.company, controls.singleDate)
          : fetchForecastPeriod(controls.company, controls.startDate, controls.endDate);

      const [predRes, featRes] = await Promise.all([
        predPromise,
        fetchInfluentialFeatures(controls.company),
      ]);

      setPredResult(predRes.data);
      setFeatures(featRes.data.top_features);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setPredError(detail ?? 'Prediction failed. Check the backend is running.');
    } finally {
      setPredLoading(false);
    }
  }

  return (
    <div className="app">
      <Header />

      <main className="main-content">
        <Controls
          state={controls}
          onChange={handleChange}
          onRun={handleRun}
          loading={predLoading}
        />

        {/* Chart section */}
        <div className="section">
          {chartLoading && <p className="status-text">Loading price history…</p>}
          {chartError && <p className="error-text">{chartError}</p>}
          {!chartLoading && !chartError && chartData.length > 0 && (
            <StockChart
              data={chartData}
              company={controls.company}
              chartType={chartType}
              onToggleType={setChartType}
            />
          )}
        </div>

        {/* Prediction results section */}
        <div className="section">
          <PredictionResults
            result={predResult}
            features={features}
            predType={controls.predType}
            error={predError}
          />
        </div>
      </main>
    </div>
  );
}
