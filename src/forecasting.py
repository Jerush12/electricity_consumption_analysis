# src/forecasting.py
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from joblib import dump
from .utils import build_windows, evaluate_regression
from .config import FORECAST_LAG, TEST_FRACTION, FIG_DIR, TABLE_DIR
import matplotlib.pyplot as plt

def prepare_for_forecast(df, lag=FORECAST_LAG):
    series = df['Global_active_power'].copy()
    # fill small gaps by interpolation
    series = series.interpolate(limit_direction='both')
    X, y, dates = build_windows(series, lag)
    # split temporally
    split = int((1 - TEST_FRACTION) * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    dates_test = dates[split:]
    # flatten features (lag vectors)
    X_train_flat = X_train.reshape(X_train.shape[0], -1)
    X_test_flat = X_test.reshape(X_test.shape[0], -1)
    return X_train_flat, X_test_flat, y_train, y_test, dates_test

def train_and_evaluate(df, lag=FORECAST_LAG):
    X_train, X_test, y_train, y_test, dates_test = prepare_for_forecast(df, lag)
    results = {}

    # Linear Regression baseline
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    pred_lr = lr.predict(X_test)
    metrics_lr = evaluate_regression(y_test, pred_lr)
    results['LinearRegression'] = {'model': lr, 'pred': pred_lr, 'metrics': metrics_lr}

    # Random Forest
    rf = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    pred_rf = rf.predict(X_test)
    metrics_rf = evaluate_regression(y_test, pred_rf)
    results['RandomForest'] = {'model': rf, 'pred': pred_rf, 'metrics': metrics_rf}

    # Save predictions
    pred_df = pd.DataFrame({
        'datetime': dates_test,
        'actual': y_test,
        'pred_lr': pred_lr,
        'pred_rf': pred_rf
    })
    pred_df.to_csv(f"{TABLE_DIR}/forecast_predictions.csv", index=False)

    # Plot predicted vs actual (use RF)
    plt.figure(figsize=(14,4))
    plt.plot(pred_df['datetime'], pred_df['actual'], label='Actual', lw=0.9)
    plt.plot(pred_df['datetime'], pred_df['pred_rf'], label='Predicted (RF)', lw=0.9)
    plt.title('Actual vs Predicted Global_active_power (1-hour ahead) — RandomForest')
    plt.xlabel('Datetime'); plt.ylabel('Global_active_power (kW)')
    plt.legend()
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/forecast_actual_vs_pred.png", dpi=150); plt.close()

    # Save models
    dump(rf, f"{TABLE_DIR}/rf_forecast_model.joblib")
    dump(lr, f"{TABLE_DIR}/lr_forecast_model.joblib")

    return results, pred_df
