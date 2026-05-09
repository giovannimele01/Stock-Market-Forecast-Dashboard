# import pandas as pd
# import numpy as np
# import optuna
# import xgboost
# from sklearn.model_selection import train_test_split

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.metrics import mean_squared_error
from pmdarima import auto_arima


os.chdir(r"C:\Users\giovi\OneDrive\Documenti\ProgettoStocks")
# =========================================================
# 1. LOAD DATA
# =========================================================

# Example: CSV with columns -> Date, Close
df = pd.read_csv("GOOGL_DB.csv")
df = df[["Date", "Close"]]

# Convert date column
df["Date"] = pd.to_datetime(df["Date"])

# Set date as index
df.set_index("Date", inplace=True)

# Use stock closing prices
series = df["Close"]

# Optional: remove missing values
series = series.dropna()

# =========================================================
# 2. TRAIN / TEST SPLIT
# =========================================================

train_size = int(len(series) * 0.8)

train = series[:train_size]
test = series[train_size:]

# =========================================================
# 3. FIND BEST SARIMA PARAMETERS
# =========================================================

# Seasonal=True only if you expect seasonality
# m = seasonal period
# Example:
# m=5   -> weekly seasonality on trading days
# m=12  -> monthly seasonality
# m=252 -> yearly trading seasonality

auto_model = auto_arima(
    train,
    seasonal=True,
    m=5,
    trace=True,
    error_action='ignore',
    suppress_warnings=True,
    stepwise=True
)

print(auto_model.summary())

# =========================================================
# 4. TRAIN SARIMAX MODEL
# =========================================================

model = SARIMAX(
    train,
    order=auto_model.order,
    seasonal_order=auto_model.seasonal_order,
    enforce_stationarity=False,
    enforce_invertibility=False
)

results = model.fit()

print(results.summary())

# =========================================================
# 5. FORECAST
# =========================================================

forecast = results.forecast(steps=len(test))

# =========================================================
# 6. EVALUATION
# =========================================================

rmse = np.sqrt(mean_squared_error(test, forecast))

print(f"RMSE: {rmse}")

# =========================================================
# 7. PLOT RESULTS
# =========================================================

plt.figure(figsize=(12,6))

plt.plot(train.index, train, label="Train")
plt.plot(test.index, test, label="Test")
plt.plot(test.index, forecast, label="Forecast")

plt.legend()
plt.title("SARIMAX Forecast")
plt.xlabel("Date")
plt.ylabel("Stock Price")

plt.show()

# ====================================

# ====================================
results.save("sarimax_model.pkl")

















