// Interactive stock chart with line / candlestick toggle using lightweight-charts v5
import { useEffect, useRef } from 'react';
import { createChart, CandlestickSeries, LineSeries } from 'lightweight-charts';

export default function StockChart({ data, company, chartType, onToggleType }) {
  const containerRef = useRef(null);
  const chartRef = useRef(null);
  const seriesRef = useRef(null);

  // Create the chart instance once on mount, destroy on unmount
  useEffect(() => {
    if (!containerRef.current) return;

    const chart = createChart(containerRef.current, {
      layout: {
        background: { color: '#161b22' },
        textColor: '#c9d1d9',
      },
      grid: {
        vertLines: { color: '#21262d' },
        horzLines: { color: '#21262d' },
      },
      crosshair: { mode: 1 },
      rightPriceScale: { borderColor: '#30363d' },
      timeScale: { borderColor: '#30363d', timeVisible: true },
      width: containerRef.current.clientWidth,
      height: 380,
    });

    // Keep chart width in sync with container resize
    const observer = new ResizeObserver(() => {
      if (containerRef.current) {
        chart.applyOptions({ width: containerRef.current.clientWidth });
      }
    });
    observer.observe(containerRef.current);

    chartRef.current = chart;

    return () => {
      observer.disconnect();
      chart.remove();
      // Clear the series ref so the data effect does not try to remove a series
      // from the destroyed chart when StrictMode remounts the component
      seriesRef.current = null;
    };
  }, []);

  // Re-draw the series whenever data or chart type changes
  useEffect(() => {
    if (!chartRef.current || !data || data.length === 0) return;

    // Remove old series before adding the new one
    if (seriesRef.current) {
      chartRef.current.removeSeries(seriesRef.current);
      seriesRef.current = null;
    }

    if (chartType === 'candlestick') {
      const series = chartRef.current.addSeries(CandlestickSeries, {
        upColor: '#00c853',
        downColor: '#ff1744',
        borderUpColor: '#00c853',
        borderDownColor: '#ff1744',
        wickUpColor: '#00c853',
        wickDownColor: '#ff1744',
      });
      series.setData(
        data.map((d) => ({ time: d.date, open: d.open, high: d.high, low: d.low, close: d.close }))
      );
      seriesRef.current = series;
    } else {
      const series = chartRef.current.addSeries(LineSeries, {
        color: '#00d4a7',
        lineWidth: 2,
      });
      series.setData(data.map((d) => ({ time: d.date, value: d.close })));
      seriesRef.current = series;
    }

    chartRef.current.timeScale().fitContent();
  }, [data, chartType]);

  return (
    <div className="chart-card">
      <div className="chart-header">
        <h2 className="section-title">{company} — Price History</h2>
        <div className="chart-toggle">
          <button
            className={`toggle-btn ${chartType === 'line' ? 'active' : ''}`}
            onClick={() => onToggleType('line')}
          >
            Line
          </button>
          <button
            className={`toggle-btn ${chartType === 'candlestick' ? 'active' : ''}`}
            onClick={() => onToggleType('candlestick')}
          >
            Candlestick
          </button>
        </div>
      </div>
      <div ref={containerRef} />
    </div>
  );
}
