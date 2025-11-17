# generate_placeholder_images.py
# Creates placeholder PNGs for the report expected filenames.
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm

ROOT = os.path.abspath(os.path.dirname(__file__))
FIG_DIR = os.path.join(ROOT, 'outputs', 'figures')
os.makedirs(FIG_DIR, exist_ok=True)

def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("Saved:", path)

# 1) Time series (long)
t = np.arange(0, 24*30)  # 30 days hourly
series = 1.2 + 0.8*np.sin(2*np.pi*t/24) + 0.4*np.sin(2*np.pi*t/24/7) + 0.3*np.random.randn(len(t))
fig, ax = plt.subplots(figsize=(10,3))
ax.plot(series, lw=0.8, color='#1f77b4')
ax.set_title('Global_active_power — hourly (simulated)')
ax.set_ylabel('kW')
ax.set_xlabel('Hour index (sim)')
ax.grid(alpha=0.15)
save(fig, 'time_series_global_active_power.png')

# 2) Hourly pattern
hours = np.arange(0,24)
hourly = 1.0 + 0.8*np.sin(2*np.pi*(hours-7)/24) + 0.15*np.random.randn(len(hours))
fig, ax = plt.subplots(figsize=(8,3))
ax.plot(hours, hourly, marker='o', lw=2, color='#7c5cff')
ax.set_title('Average hourly Global_active_power (simulated)')
ax.set_xlabel('Hour of day')
ax.set_ylabel('kW')
ax.set_xticks(hours)
ax.grid(alpha=0.12)
save(fig, 'hourly_pattern.png')

# 3) Hour vs weekday heatmap
week = np.arange(7)
H = np.zeros((24,7))
for h in range(24):
    for d in range(7):
        H[h,d] = 0.8 + 0.9*np.sin(2*np.pi*(h-7)/24) + 0.2*(d in (5,6)) + 0.15*np.random.randn()
fig, ax = plt.subplots(figsize=(8,4))
c = ax.imshow(H, aspect='auto', origin='lower', cmap=cm.viridis)
ax.set_yticks(range(0,24,3)); ax.set_yticklabels(range(0,24,3))
ax.set_xticks(range(7)); ax.set_xticklabels(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])
ax.set_title('Hour vs Weekday mean Global_active_power (simulated)')
fig.colorbar(c, ax=ax, orientation='vertical', fraction=0.05)
save(fig, 'hourday_heatmap.png')

# 4) Forecast actual vs predicted
n = 200
x = np.arange(n)
actual = 1.0 + 0.8*np.sin(2*np.pi*x/24) + 0.25*np.random.randn(n)
pred = actual + 0.15*np.random.randn(n)
fig, ax = plt.subplots(figsize=(10,3))
ax.plot(x, actual, label='Actual', lw=1)
ax.plot(x, pred, label='Predicted (RF)', lw=1, alpha=0.9)
ax.set_title('Actual vs Predicted Global_active_power (simulated)')
ax.set_xlabel('Time index')
ax.set_ylabel('kW')
ax.legend()
ax.grid(alpha=0.12)
save(fig, 'forecast_actual_vs_pred.png')

# 5) Anomalies plot
n = 300
x = np.arange(n)
vals = 1.0 + 0.6*np.sin(2*np.pi*x/24) + 0.2*np.random.randn(n)
# inject anomalies
anoms_idx = np.random.choice(np.arange(20, n-20), size=8, replace=False)
vals[anoms_idx] += np.random.choice([3.0,-2.5], size=len(anoms_idx))
fig, ax = plt.subplots(figsize=(10,3))
ax.plot(x, vals, lw=0.8)
ax.scatter(anoms_idx, vals[anoms_idx], color='red', s=20, label='Anomaly')
ax.set_title('Anomalies detected (simulated)')
ax.set_xlabel('Time index')
ax.set_ylabel('kW')
ax.legend()
ax.grid(alpha=0.12)
save(fig, 'anomalies_isolationforest.png')

# 6) Daily profile clusters
days = 10
fig, ax = plt.subplots(figsize=(10,4))
for i in range(days):
    profile = 1.0 + 0.8*np.sin(2*np.pi*(np.arange(24)-6)/24) + 0.2*np.random.randn(24) + (i%3)*0.7
    ax.plot(np.arange(24), profile, alpha=0.9, lw=1)
ax.set_xticks(range(24))
ax.set_xlabel('Hour')
ax.set_ylabel('kW')
ax.set_title('Daily profiles — clusters (simulated)')
ax.grid(alpha=0.12)
save(fig, 'daily_profiles_clusters.png')

print("All placeholder images created in:", FIG_DIR)
