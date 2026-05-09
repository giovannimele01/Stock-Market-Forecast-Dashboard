import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import optuna
import os
import warnings
import joblib

from xgboost import XGBClassifier
from sklearn.metrics import f1_score, classification_report, ConfusionMatrixDisplay

optuna.logging.set_verbosity(optuna.logging.WARNING)
warnings.filterwarnings("ignore")

os.chdir(r"C:\Users\giovi\OneDrive\Documenti\ProgettoStocks")

# =========================================================
# CONFIGURATION: set the market ticker to run the pipeline on
# =========================================================

MARKET_NAME = "GOOGL"

# =========================================================
# 1. LOAD DATA
# =========================================================

df = pd.read_csv(f"{MARKET_NAME}_DB.csv")
df["Date"] = pd.to_datetime(df["Date"])
df.set_index("Date", inplace=True)
df = df[["Close", "High", "Low", "Open", "Volume"]].copy()

# =========================================================
# 2. FEATURE ENGINEERING
# =========================================================

# Log return and binary target (1 = up, 0 = down)
df["LogReturn"] = np.log(df["Close"] / df["Close"].shift(1))
df["Target"] = (df["LogReturn"] > 0).astype(int)

# Lagged log-returns (1 to 5 days)
for lag in range(1, 6):
    df[f"LagReturn_{lag}"] = df["LogReturn"].shift(lag)

# 10-day moving average of daily volume percentage changes
df["VolumeMA"] = df["Volume"].pct_change().rolling(10).mean()

# RSI (14-day)
def compute_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

df["RSI"] = compute_rsi(df["Close"])

# Moving Average Crossover: SMA_20 - SMA_50
df["MAC"] = df["Close"].rolling(20).mean() - df["Close"].rolling(50).mean()

df.dropna(inplace=True)

FEATURE_COLS = [
    "LagReturn_1", "LagReturn_2", "LagReturn_3", "LagReturn_4", "LagReturn_5",
    "VolumeMA", "RSI", "MAC",
]

#==========================================================
# 2.1 SAVE THE FINAL DATASET
#==========================================================
df.to_csv(f"{MARKET_NAME}_DB_FINAL.csv")

# =========================================================
# 3. TRAIN / TEST SPLIT  (test = full year 2024)
# =========================================================

train_val = df[df.index.year < 2024]
test_df   = df[df.index.year == 2024]

X_train_val = train_val[FEATURE_COLS]
y_train_val = train_val["Target"]
X_test      = test_df[FEATURE_COLS]
y_test      = test_df["Target"]

#print(y_train_val.value_counts(normalize=True)) class are balanced in the training set

# =========================================================
# 4. WALK-FORWARD VALIDATION FOLDS
# =========================================================

N_FOLDS      = 5
TRAIN_WINDOW = 500   # ~2 years of trading days
VAL_WINDOW   = 125   # ~6 months of trading days

n    = len(X_train_val)
step = (n - TRAIN_WINDOW - VAL_WINDOW) // (N_FOLDS - 1)

folds = []
for i in range(N_FOLDS):
    t_start = i * step
    t_end   = t_start + TRAIN_WINDOW
    v_end   = t_end + VAL_WINDOW
    folds.append((
        X_train_val.iloc[t_start:t_end],
        y_train_val.iloc[t_start:t_end],
        X_train_val.iloc[t_end:v_end],
        y_train_val.iloc[t_end:v_end],
    ))

# =========================================================
# 5. OPTUNA OPTIMIZATION
# =========================================================

def objective(trial: optuna.Trial) -> float:
    params = {
        "n_estimators":     trial.suggest_int("n_estimators", 100, 500),
        "max_depth":        trial.suggest_int("max_depth", 3, 8),
        "learning_rate":    trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
        "subsample":        trial.suggest_float("subsample", 0.6, 1.0),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
        "reg_alpha":        trial.suggest_float("reg_alpha", 0.0, 1.0),
        "reg_lambda":       trial.suggest_float("reg_lambda", 0.5, 2.0),
    }

    f1_scores = []
    for X_tr, y_tr, X_val, y_val in folds:
        # scale_pos_weight compensates for class imbalance: neg/pos ratio from train only
        neg, pos = (y_tr == 0).sum(), (y_tr == 1).sum()
        spw = neg / pos if pos > 0 else 1.0
        clf = XGBClassifier(**params, scale_pos_weight=spw, eval_metric="logloss", random_state=42)
        clf.fit(X_tr, y_tr)
        y_pred = clf.predict(X_val)
        f1_scores.append(f1_score(y_val, y_pred, zero_division=0))

    return float(np.mean(f1_scores))

study = optuna.create_study(direction="maximize")
study.optimize(objective, n_trials=50, show_progress_bar=True)

best_params = study.best_params
print(f"\nBest Optuna params: {best_params}")
print(f"Best WFV F1 (avg across folds): {study.best_value:.4f}")

# =========================================================
# 6. FINAL MODEL TRAINING
# =========================================================

neg_final, pos_final = (y_train_val == 0).sum(), (y_train_val == 1).sum()
spw_final = neg_final / pos_final if pos_final > 0 else 1.0
final_model = XGBClassifier(**best_params, scale_pos_weight=spw_final, eval_metric="logloss", random_state=42)
final_model.fit(X_train_val, y_train_val)

# =========================================================
# 7. TEST SET EVALUATION
# =========================================================

y_pred  = final_model.predict(X_test)
test_f1 = f1_score(y_test, y_pred)

print(f"\nTest F1 Score: {test_f1:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=["Down", "Up"]))

fig, ax = plt.subplots(figsize=(6, 5))
ConfusionMatrixDisplay.from_predictions(
    y_test, y_pred,
    display_labels=["Down", "Up"],
    ax=ax,
)
plt.title(f"{MARKET_NAME} — XGBoost Confusion Matrix (Test 2024)")
plt.tight_layout()
plt.show()

importances = pd.Series(final_model.feature_importances_, index=FEATURE_COLS).sort_values(ascending=False)
importances.plot(kind="bar", figsize=(8, 4), title=f"{MARKET_NAME} — Feature Importances")
plt.tight_layout()
plt.show()

# =========================================================
# 8. SAVE MODEL
# =========================================================

joblib.dump(final_model, f"{MARKET_NAME}_xgb.pkl")
print(f"Model saved as {MARKET_NAME}_xgb.pkl")
