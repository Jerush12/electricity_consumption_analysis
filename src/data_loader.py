import pandas as pd
import numpy as np
from .utils import parse_datetime
from .config import RESAMPLE_FREQ

DEFAULT_COLS = ['Date','Time','Global_active_power','Global_reactive_power','Voltage','Global_intensity','Sub_metering_1','Sub_metering_2','Sub_metering_3']

def load_ucihousehold(path):
    # Try normal read first
    try:
        df = pd.read_csv(path, sep=';', header=0, low_memory=False, na_values='?')
        # If header looks wrong (e.g., first column name is not 'Date'), re-read with no header
        if 'Date' not in df.columns:
            raise ValueError('Header missing or corrupted')
    except Exception:
        # read without header and assign default names
        df = pd.read_csv(path, sep=';', header=None, low_memory=False, na_values='?')
        # If row length is greater than expected, truncate extra columns
        if df.shape[1] >= len(DEFAULT_COLS):
            df = df.iloc[:, :len(DEFAULT_COLS)]
        df.columns = DEFAULT_COLS

    # now proceed like before: parse datetime and coerce numerics
    df = parse_datetime(df, date_col='Date', time_col='Time')
    df = df.dropna(subset=['datetime']).copy()
    num_cols = ['Global_active_power','Global_reactive_power','Voltage','Global_intensity','Sub_metering_1','Sub_metering_2','Sub_metering_3']
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')
        else:
            df[c] = np.nan
    df = df.set_index('datetime').sort_index()
    df_hour = df.resample(RESAMPLE_FREQ).mean(numeric_only=True)
    df_hour['Sub_metering_total'] = df_hour[['Sub_metering_1','Sub_metering_2','Sub_metering_3']].sum(axis=1, skipna=True)
    keep_cols = ['Global_active_power','Global_reactive_power','Voltage','Global_intensity','Sub_metering_1','Sub_metering_2','Sub_metering_3','Sub_metering_total']
    df_hour = df_hour.reindex(columns=keep_cols)
    df_hour = df_hour[~df_hour['Global_active_power'].isna()]
    return df_hour
