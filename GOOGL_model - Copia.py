import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import optuna
import os
import warnings

from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.metrics import mean_squared_error

optuna.logging.set_verbosity(optuna.logging.WARNING)
warnings.filterwarnings("ignore")

os.chdir(r"C:\Users\giovi\OneDrive\Documenti\ProgettoStocks")

# =========================================================
# CONFIGURATION: set the market ticker to run the pipeline on
# =========================================================

MARKET_NAME = "AAPL"

# =========================================================
# 1. LOAD DATA
# =========================================================

df = pd.read_csv(f"{MARKET_NAME}_DB.csv")
df = df[["Date", "Close"]]
df["Date"] = pd.to_datetime(df["Date"])
df.set_index("Date", inplace=True)

series = df["Close"].dropna()

# =========================================================
# 2. TRAIN / TEST SPLIT
# =========================================================

train_size = int(len(series) * 0.8)
train = series[:train_size]
test  = series[train_size:]

# Inner split of train for Optuna validation
val_size  = int(len(train) * 0.2)
train_opt = train[: len(train) - val_size]
val       = train[len(train) - val_size :]

# =========================================================
# 3. OPTUNA OPTIMIZATION
# =========================================================

SEASONAL_PERIOD = 5  # weekly trading-day seasonality

def objective(trial: optuna.Trial) -> float:
    p = trial.suggest_int("p", 0, 3)
    d = trial.suggest_int("d", 0, 2)
    q = trial.suggest_int("q", 0, 3)
    P = trial.suggest_int("P", 0, 2)
    D = trial.suggest_int("D", 0, 1)
    Q = trial.suggest_int("Q", 0, 2)

    try:
        model = SARIMAX(
            train_opt,
            order=(p, d, q),
            seasonal_order=(P, D, Q, SEASONAL_PERIOD),
            enforce_stationarity=False,
            enforce_invertibility=False,
        )
        result = model.fit(disp=False)
        forecast = result.forecast(steps=len(val))
        rmse = np.sqrt(mean_squared_error(val, forecast))
        return rmse
    except Exception:
        # Return a large penalty for failed fits
        return float("inf")

study = optuna.create_study(direction="minimize")
study.optimize(objective, n_trials=50, show_progress_bar=True)

best_params = study.best_params
print(f"\nBest Optuna params: {best_params}")
print(f"Best validation RMSE: {study.best_value:.4f}")

best_order = (best_params["p"], best_params["d"], best_params["q"])
best_seasonal_order = (
    best_params["P"],
    best_params["D"],
    best_params["Q"],
    SEASONAL_PERIOD,
)

# =========================================================
# 4. TRAIN FINAL SARIMAX MODEL
# =========================================================

final_model = SARIMAX(
    train,
    order=best_order,
    seasonal_order=best_seasonal_order,
    enforce_stationarity=False,
    enforce_invertibility=False,
)

results = final_model.fit(disp=False)
print(results.summary())

# =========================================================
# 5. FORECAST
# =========================================================

forecast = results.forecast(steps=len(test))

# =========================================================
# 6. EVALUATION
# =========================================================

rmse = np.sqrt(mean_squared_error(test, forecast))
print(f"\nTest RMSE: {rmse:.4f}")

# =========================================================
# 7. PLOT RESULTS
# =========================================================

plt.figure(figsize=(12, 6))
plt.plot(train.index, train, label="Train")
plt.plot(test.index, test, label="Test")
plt.plot(test.index, forecast, label="Forecast (Optuna-tuned)")
plt.legend()
plt.title("SARIMAX Forecast — Optuna-tuned parameters")
plt.xlabel("Date")
plt.ylabel("Stock Price")
plt.tight_layout()
plt.show()

# =========================================================
# 8. SAVE MODEL
# =========================================================

results.save(f"{MARKET_NAME}_sarimax_model.pkl")
