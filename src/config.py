import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(ROOT, 'data')
OUTPUT_DIR = os.path.join(ROOT, 'outputs')
FIG_DIR = os.path.join(OUTPUT_DIR, 'figures')
TABLE_DIR = os.path.join(OUTPUT_DIR, 'tables')

# Forecasting settings
RESAMPLE_FREQ = 'H'      # resample original data to hourly
FORECAST_LAG = 24        # use previous 24 hours to predict next hour
TEST_FRACTION = 0.2

# Clustering
CLUSTERS = 3

# Create output folders if missing
for d in [OUTPUT_DIR, FIG_DIR, TABLE_DIR]:
    os.makedirs(d, exist_ok=True)
