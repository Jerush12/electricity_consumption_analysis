# src/unsupervised.py
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from .config import CLUSTERS, FIG_DIR, TABLE_DIR
import matplotlib.pyplot as plt

def detect_anomalies(df):
    """
    Use IsolationForest on rolling window features or single-hour value.
    Here we use IsolationForest on the hourly Global_active_power values with some context:
    features: [value, value_prev1, value_prev24]
    """
    ser = df['Global_active_power'].copy()
    df_feat = pd.DataFrame({
        'val': ser,
        'lag1': ser.shift(1),
        'lag24': ser.shift(24)
    }).dropna()
    X = df_feat.values
    iso = IsolationForest(n_estimators=200, contamination=0.01, random_state=42)
    iso.fit(X)
    preds = iso.predict(X)  # -1 anomaly, 1 normal
    df_feat['anomaly'] = (preds == -1)
    df_feat['datetime'] = df_feat.index
    df_feat.to_csv(f"{TABLE_DIR}/anomaly_flags.csv", index=False)

    # Plot anomalies on time series sample
    anomalies = df_feat[df_feat['anomaly']]
    plt.figure(figsize=(14,4))
    plt.plot(df.index, df['Global_active_power'], lw=0.5, label='Global_active_power')
    plt.scatter(anomalies['datetime'], anomalies['val'], color='red', s=8, label='Anomaly')
    plt.title('Anomalies detected by IsolationForest')
    plt.xlabel('Datetime'); plt.ylabel('Global_active_power (kW)')
    plt.legend()
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/anomalies_isolationforest.png", dpi=150); plt.close()

    return df_feat[['datetime','val','anomaly']]

def cluster_daily_profiles(df, n_clusters=CLUSTERS):
    """
    Aggregate hourly series into daily 24-dim vectors, cluster days into groups.
    """
    # Ensure complete days: pivot table index=date, columns=hour 0..23
    df_daily = df['Global_active_power'].copy().to_frame()
    df_daily['date'] = df_daily.index.date
    df_daily['hour'] = df_daily.index.hour
    pivot = df_daily.pivot_table(index='date', columns='hour', values='Global_active_power', aggfunc='mean')
    pivot = pivot.dropna()  # drop incomplete days
    # standardize rows
    scaler = StandardScaler()
    X = scaler.fit_transform(pivot.values)
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=20)
    labels = kmeans.fit_predict(X)
    pivot['cluster'] = labels
    # Map cluster centers to interpretable order (low->high avg)
    centers = kmeans.cluster_centers_.mean(axis=1)
    order = np.argsort(centers)
    map_cat = {order[0]:'Low-use', order[1]:'Medium-use', order[2]:'High-use'}
    pivot['cluster_cat'] = pivot['cluster'].map(map_cat)
    pivot.to_csv(f"{TABLE_DIR}/daily_profile_clusters.csv")
    # Plot average daily profile per cluster
    plt.figure(figsize=(10,6))
    for lab in sorted(pivot['cluster'].unique()):
        mean_profile = pivot[pivot['cluster']==lab].iloc[:,:24].mean()
        plt.plot(range(24), mean_profile, label=f"Cluster {lab} ({map_cat[lab]})")
    plt.xticks(range(24)); plt.xlabel('Hour'); plt.ylabel('Global_active_power (kW)')
    plt.title('Average daily profiles by cluster')
    plt.legend(); plt.tight_layout(); plt.savefig(f"{FIG_DIR}/daily_profiles_clusters.png", dpi=150); plt.close()
    return pivot.reset_index().rename(columns={'index':'date'})
