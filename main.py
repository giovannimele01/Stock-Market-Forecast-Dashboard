# -*- coding: utf-8 -*-
"""
Created on Sat Apr 25 12:27:27 2026

@author: giovi
"""

import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
import joblib
import pandas as pd
from pydantic import BaseModel
from typing import List, Literal
from sklearn.metrics import confusion_matrix, f1_score

# Absolute path to the directory where this file lives — works on any OS
BASE_DIR = Path(__file__).parent

FEATURE_COLS = [
    "LagReturn_1", "LagReturn_2", "LagReturn_3", "LagReturn_4", "LagReturn_5",
    "VolumeMA", "RSI", "MAC",
]

app = FastAPI()

# FRONTEND_URL can be set as an environment variable on the server (e.g. Render).
# Falls back to localhost for local development.
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class StockPoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float


class PredictionPoint(BaseModel):
    prediction_date: date
    predicted_prob: float
    predicted_class: Literal["Up", "Down"]
    true_class: Literal["Up", "Down"]


class PredictionPeriod(BaseModel):
    starting_date: date
    ending_date: date
    confusion_matrix: List[List[int]]
    f1_score: float


class ImportantFeatures(BaseModel):
    top_features: List[str]


@app.get("/")
async def root():
    return {"message": "Server is on! Check it on /docs"}


@app.get("/forecast", response_model=PredictionPoint)
def forecast(market_name: str = Query(max_length=5, pattern=r"^[A-Z]+$"), date_pred: date = Query(...)):
    try:
        model = joblib.load(BASE_DIR / f"{market_name}_xgb.pkl")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Model not found")

    df_for_pred = pd.read_csv(BASE_DIR / f"{market_name}_DB_FINAL.csv")
    df_for_pred["Date"] = pd.to_datetime(df_for_pred["Date"]).dt.normalize()

    data_line = df_for_pred[df_for_pred["Date"] == pd.Timestamp(date_pred)]

    if data_line.empty:
        raise HTTPException(status_code=404, detail="No data available for this date. Try a new one")

    x = data_line[FEATURE_COLS]
    y = data_line["Target"].values[0]

    prediction = model.predict(x)[0]
    pred_prob = model.predict_proba(x)[0][1]

    prediction_market = "Up" if prediction == 1 else "Down"
    y_true = "Up" if y == 1 else "Down"

    return PredictionPoint(
        prediction_date=date_pred,
        predicted_prob=float(pred_prob),
        predicted_class=prediction_market,
        true_class=y_true,
    )


@app.get("/forecast_period", response_model=PredictionPeriod)
def forecast_period(market_name: str = Query(max_length=5, pattern=r"^[A-Z]+$"), start_date: date = Query(...), end_date: date = Query(...)):
    """Returns confusion matrix and F1 score for all predictions in the given date range."""
    if end_date < start_date:
        raise HTTPException(status_code=400, detail="end_date must be >= start_date")

    try:
        model = joblib.load(BASE_DIR / f"{market_name}_xgb.pkl")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Model not found")

    df = pd.read_csv(BASE_DIR / f"{market_name}_DB_FINAL.csv")
    df["Date"] = pd.to_datetime(df["Date"]).dt.normalize()

    mask = (df["Date"] >= pd.Timestamp(start_date)) & (df["Date"] <= pd.Timestamp(end_date))
    period_data = df[mask]

    if period_data.empty:
        raise HTTPException(status_code=404, detail="No data available for the specified period")

    x = period_data[FEATURE_COLS]
    y_true = period_data["Target"].values
    y_pred = model.predict(x)

    cm = confusion_matrix(y_true, y_pred).tolist()
    score = float(f1_score(y_true, y_pred))

    return PredictionPeriod(
        starting_date=start_date,
        ending_date=end_date,
        confusion_matrix=cm,
        f1_score=score,
    )


@app.get("/influential_features", response_model=ImportantFeatures)
def influential_features(market_name: str = Query(max_length=5, pattern=r"^[A-Z]+$")):
    """For a given pre-trained model, returns the 3 most important features."""
    try:
        model = joblib.load(BASE_DIR / f"{market_name}_xgb.pkl")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Model not found")

    importances = pd.Series(model.feature_importances_, index=FEATURE_COLS).sort_values(ascending=False)
    top3_features = importances.index[:3].tolist()

    return ImportantFeatures(top_features=top3_features)


@app.get("/stock_history", response_model=List[StockPoint])
def stock_history(market_name: str = Query(max_length=5, pattern=r"^[A-Z]+$")):
    """Returns the full OHLC price history for a given company."""
    try:
        df = pd.read_csv(BASE_DIR / f"{market_name}_DB_FINAL.csv")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Data not found for this market")

    df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
    records = (
        df[["Date", "Open", "High", "Low", "Close"]]
        .rename(columns={"Date": "date", "Open": "open", "High": "high", "Low": "low", "Close": "close"})
        .to_dict(orient="records")
    )
    return records
