// Centralized API calls to the FastAPI backend
import axios from 'axios';

// In development this reads from frontend/.env, in production from frontend/.env.production
const BASE_URL = import.meta.env.VITE_API_URL;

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
