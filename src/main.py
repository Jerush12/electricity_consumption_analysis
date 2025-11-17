# src/main.py
import argparse
import os
from .data_loader import load_ucihousehold
from .eda import time_series_and_anomalies, hourly_daily_patterns
from .forecasting import train_and_evaluate
from .unsupervised import detect_anomalies, cluster_daily_profiles
from .ai_rules import example_rule_output
from .config import TABLE_DIR, FIG_DIR

def run_pipeline(data_path):
    print("Loading data from:", data_path)
    df_hour = load_ucihousehold(data_path)
    print("Data loaded. Rows (hourly):", len(df_hour))
    # Task 1 - EDA
    print("Running EDA...")
    missing, ab_df, ts_plot = time_series_and_anomalies(df_hour)
    print("Saved time series plot:", ts_plot)
    h_plot, heat_plot = hourly_daily_patterns(df_hour)
    print("Saved hourly/heatmap plots:", h_plot, heat_plot)

    # Task 2 - Forecasting
    print("Running forecasting (1-hour ahead)...")
    results, pred_df = train_and_evaluate(df_hour)
    for name, info in results.items():
        print(f"Model: {name}, Metrics: {info['metrics']}")
    print("Forecasting done. Predictions saved to outputs/tables/forecast_predictions.csv")

    # Task 3 - Unsupervised
    print("Detecting anomalies...")
    anomalies_df = detect_anomalies(df_hour)
    print("Anomalies saved to outputs/tables/anomaly_flags.csv")
    print("Clustering daily profiles...")
    daily_clusters = cluster_daily_profiles(df_hour)
    print("Daily clustering saved to outputs/tables/daily_profile_clusters.csv")

    # Task 4 - AI Rule-based categorizer
    print("Generating example AI rule-based output (based on last prediction if available)...")
    # pick a predicted value (last RF pred if present)
    pred_val = None
    try:
        import pandas as pd
        preds = pd.read_csv(os.path.join(TABLE_DIR, 'forecast_predictions.csv'))
        pred_val = preds['pred_rf'].iloc[-1]
    except Exception:
        # fallback to last observed hourly
        pred_val = df_hour['Global_active_power'].iloc[-1]
    # simple thresholds: 25th and 75th percentiles from historical hourly values
    low_th = df_hour['Global_active_power'].quantile(0.25)
    med_th = df_hour['Global_active_power'].quantile(0.75)
    thresholds = (low_th, med_th)
    out = example_rule_output(pred_val, thresholds)
    print("Example AI output (saved to outputs/tables/ai_example_output.csv):")
    print(out)

    print("\nPipeline completed. Check outputs/figures and outputs/tables for results.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Electricity Consumption Analysis Pipeline')
    parser.add_argument('--data_path', type=str, required=True, help='Path to household_power_consumption.txt')
    args = parser.parse_args()
    run_pipeline(args.data_path)
