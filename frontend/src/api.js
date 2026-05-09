// Centralized API calls to the FastAPI backend
import axios from 'axios';

const BASE_URL = 'http://localhost:8000';

export const fetchStockHistory = (marketName) =>
  axios.get(`${BASE_URL}/stock_history`, { params: { market_name: marketName } });

export const fetchForecast = (marketName, datePred) =>
  axios.get(`${BASE_URL}/forecast`, { params: { market_name: marketName, date_pred: datePred } });

export const fetchForecastPeriod = (marketName, startDate, endDate) =>
  axios.get(`${BASE_URL}/forecast_period`, {
    params: { market_name: marketName, start_date: startDate, end_date: endDate },
  });

export const fetchInfluentialFeatures = (marketName) =>
  axios.get(`${BASE_URL}/influential_features`, { params: { market_name: marketName } });
