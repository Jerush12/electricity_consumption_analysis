# src/eda.py
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from .config import FIG_DIR, TABLE_DIR
import numpy as np
from .utils import evaluate_regression

sns.set(style="whitegrid")
plt.rcParams["figure.figsize"] = (12,5)

def time_series_and_anomalies(df):
    """
    Plot hourly Global_active_power time series, detect missing/abnormal readings.
    Abnormal detection uses z-score (|z|>3) on hourly series.
    Saves PNG and returns abnormal index and missing dates.
    """
    ser = df['Global_active_power'].copy()
    # missing hourly timestamps within the time range
    full_idx = pd.date_range(ser.index.min(), ser.index.max(), freq='H')
    missing = full_idx.difference(ser.index)
    # z-score abnormal
    z = (ser - ser.mean()) / (ser.std() if ser.std() != 0 else 1.0)
    abnormal = ser[np.abs(z) > 3]

    plt.figure(figsize=(14,5))
    plt.plot(ser.index, ser.values, lw=0.6, label='Global_active_power')
    if not abnormal.empty:
        plt.scatter(abnormal.index, abnormal.values, c='red', s=10, label='Abnormal (z>3)')
    # Mark missing ranges lightly
    for d in missing[:200]:
        plt.axvline(d, color='gray', alpha=0.08)
    plt.title('Hourly Global_active_power — missing and abnormalities marked')
    plt.xlabel('Datetime'); plt.ylabel('Global_active_power (kW)')
    plt.legend()
    out = f"{FIG_DIR}/time_series_global_active_power.png"
    plt.tight_layout(); plt.savefig(out, dpi=150); plt.close()

    # Save table of abnormal values
    ab_df = pd.DataFrame({'datetime': abnormal.index, 'Global_active_power': abnormal.values})
    ab_df.to_csv(f"{TABLE_DIR}/abnormal_readings.csv", index=False)

    return missing, ab_df, out

def hourly_daily_patterns(df):
    """
    Analyze hourly-of-day and weekday patterns. Save plots.
    """
    df2 = df.copy()
    df2['hour'] = df2.index.hour
    df2['weekday'] = df2.index.day_name()
    # Hourly average
    hourly = df2.groupby('hour')['Global_active_power'].mean().reset_index()
    plt.figure(figsize=(10,4))
    sns.lineplot(data=hourly, x='hour', y='Global_active_power', marker='o')
    plt.title('Average Hourly Global_active_power (kW)')
    plt.xlabel('Hour of day'); plt.ylabel('Global_active_power')
    plt.xticks(range(0,24))
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/hourly_pattern.png", dpi=150); plt.close()

    # Weekday-hour heatmap (pivot)
    pivot = df2.pivot_table(index=df2.index.hour, columns=df2.index.day_name(), values='Global_active_power', aggfunc=np.mean)
    # Order weekdays standard
    weekday_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    pivot = pivot[weekday_order]
    plt.figure(figsize=(10,6))
    sns.heatmap(pivot, cmap='viridis', annot=False)
    plt.title('Hourly vs Weekday average Global_active_power')
    plt.xlabel('Weekday'); plt.ylabel('Hour of day')
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/hourday_heatmap.png", dpi=150); plt.close()

    hourly.to_csv(f"{TABLE_DIR}/hourly_avg.csv", index=False)
    pivot.to_csv(f"{TABLE_DIR}/hourday_pivot.csv")
    return f"{FIG_DIR}/hourly_pattern.png", f"{FIG_DIR}/hourday_heatmap.png"
