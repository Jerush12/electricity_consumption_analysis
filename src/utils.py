# src/utils.py
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

def parse_datetime(df, date_col='Date', time_col='Time'):
    # dataset uses format: Date = dd/mm/yyyy, Time = HH:MM:SS
    dt = pd.to_datetime(df[date_col].astype(str) + ' ' + df[time_col].astype(str),
                        format='%d/%m/%Y %H:%M:%S', errors='coerce')
    df['datetime'] = dt
    return df

def evaluate_regression(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = mean_squared_error(y_true, y_pred, squared=False)
    # MAPE safe version
    denom = np.maximum(np.abs(y_true), 1e-6)
    mape = np.mean(np.abs((y_true - y_pred) / denom)) * 100
    return {'MAE': mae, 'RMSE': rmse, 'MAPE(%)': mape}

def build_windows(series, n_lag):
    X, y, dates = [], [], []
    for i in range(n_lag, len(series)):
        X.append(series[i-n_lag:i].values)
        y.append(series[i])
        dates.append(series.index[i])
    return np.array(X), np.array(y), np.array(dates)
