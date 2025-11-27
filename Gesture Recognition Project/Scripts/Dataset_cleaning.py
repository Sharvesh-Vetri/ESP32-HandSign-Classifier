import argparse
import pandas as pd
import numpy as np

# ----------------------------------------------------
# CONFIGURATION
# ----------------------------------------------------

DECIMATION_MS = 50          # keep 1 sample every 50 ms (smaller -> less aggressive downsampling)
ROLLING_WINDOW = 5          # smoothing window
NORMALIZE_FLEX = False      # scale flex 01 per sensor (disabled)
BALANCE_CLASSES = True      # equalize class counts


# ----------------------------------------------------
# UTILITY FUNCTIONS
# ----------------------------------------------------

def load_file(path, label_name):
    """Load CSV, sanitize columns, fix timestamp, attach label."""
    df = pd.read_csv(path)

    # normalize column names
    df.columns = [c.strip().lower() for c in df.columns]

    rename_map = {
        'accx': 'acc_x', 'accy': 'acc_y', 'accz': 'acc_z',
        'gyrox': 'gyro_x', 'gyroy': 'gyro_y', 'gyroz': 'gyro_z',
        'flex1': 'flex_1', 'flex2': 'flex_2', 'flex3': 'flex_3'
    }
    df = df.rename(columns=rename_map)

    # ensure timestamp exists
    if 'timestamp' not in df.columns:
        df['timestamp'] = np.arange(len(df)) * 10

    # clean timestamp
    df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce')
    df = df.dropna(subset=['timestamp'])
    df['timestamp'] = df['timestamp'].astype(float)

    df['label'] = label_name
    return df


def decimate(df, interval_ms):
    """Select evenly spaced rows based on closest timestamp."""
    df = df.sort_values('timestamp')

    start = df['timestamp'].iloc[0]
    end = df['timestamp'].iloc[-1]

    # Detect timestamp units: if timestamps look like epoch seconds (large values)
    # then convert the decimation interval from milliseconds to seconds. If
    # timestamps are already in milliseconds/small numeric index, keep interval_ms.
    if df['timestamp'].max() > 1e6:
        interval = interval_ms / 1000.0
    else:
        interval = interval_ms

    target_times = np.arange(start, end, interval)

    decimated = pd.merge_asof(
        pd.DataFrame({'timestamp': target_times}),
        df,
        on='timestamp',
        direction='nearest'
    ).dropna()

    return decimated


def smooth(df, cols, win):
    """Rolling mean smoothing to reduce noise."""
    df[cols] = df[cols].rolling(win, min_periods=1).mean()
    return df


## Flex normalization removed per user request


def balance_dataset(df):
    """Downsample all classes to the size of the smallest class."""
    min_count = df['label'].value_counts().min()
    parts = [
        grp.sample(min_count, random_state=42)
        for _, grp in df.groupby('label')
    ]
    return pd.concat(parts).sample(frac=1, random_state=42)


def clean_df(df, sensor_cols, decimation_ms=DECIMATION_MS, no_decimate=False):
    """Apply decimation, smoothing and flex normalization to a single dataframe.

    Returns a dataframe with `timestamp` dropped and sensors cleaned.
    """
    # keep relevant columns if present
    cols = ['timestamp'] + [c for c in sensor_cols if c in df.columns] + ['label']
    df = df[[c for c in cols if c in df.columns]]

    # decimate per-file (skip if no_decimate)
    if not no_decimate and decimation_ms is not None and decimation_ms > 0:
        df = decimate(df, decimation_ms)

    # smooth
    df = smooth(df, [c for c in sensor_cols if c in df.columns], ROLLING_WINDOW)

    # flex normalization removed (kept raw values)

    # drop timestamp
    if 'timestamp' in df.columns:
        df = df.drop(columns=['timestamp'])

    return df


# ----------------------------------------------------
# MAIN CLEANING PIPELINE
# ----------------------------------------------------

def clean_all(balance=True, decimation_ms=DECIMATION_MS, no_decimate=False):

    # load datasets with labels
    gun = load_file("Datasets/Gun_Dataset.csv", "gun")
    three = load_file("Datasets/Three_Dataset.csv", "three")
    fist = load_file("Datasets/Fist_Bump_Dataset.csv", "fist")

    sensor_cols = [
        'acc_x', 'acc_y', 'acc_z',
        'gyro_x', 'gyro_y', 'gyro_z',
        'flex_1', 'flex_2', 'flex_3'
    ]

    # clean each file individually and save per-file cleaned CSVs
    gun_clean = clean_df(gun.copy(), sensor_cols, decimation_ms=decimation_ms, no_decimate=no_decimate)
    gun_clean.to_csv("Cleaned Datasets/Cleaned_gun.csv", index=False)

    three_clean = clean_df(three.copy(), sensor_cols, decimation_ms=decimation_ms, no_decimate=no_decimate)
    three_clean.to_csv("Cleaned Datasets/Cleaned_three.csv", index=False)

    fist_clean = clean_df(fist.copy(), sensor_cols, decimation_ms=decimation_ms, no_decimate=no_decimate)
    fist_clean.to_csv("Cleaned Datasets/Cleaned_Fist_Bump.csv", index=False)

    # merge cleaned parts
    df = pd.concat([gun_clean, three_clean, fist_clean], ignore_index=True)

    # at this point each part is already decimated/smoothed/normalized and
    # has no timestamp column; we only need to balance and shuffle.

    # balance classes (optional)
    if balance:
        df = balance_dataset(df)

    # final shuffle + index reset
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    # save final dataset
    df.to_csv("Cleaned Datasets/Cleaned_Data.csv", index=False)
    print("✔ Cleaned_Data.csv created successfully.")

    return df


# ----------------------------------------------------
# RUN CLEANING
# ----------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean gesture CSVs and produce combined dataset.")
    parser.add_argument("--no-balance", action="store_true", help="Do not downsample classes; keep all rows.")
    parser.add_argument("--no-decimate", action="store_true", help="Disable time-based decimation; keep all cleaned rows from input files.")
    parser.add_argument("--decimation-ms", type=float, default=DECIMATION_MS, help="Decimation interval in ms (smaller keeps more rows). Use 0 to disable.")
    args = parser.parse_args()

    final_df = clean_all(balance=(not args.no_balance), decimation_ms=(None if args.no_decimate or args.decimation_ms==0 else args.decimation_ms), no_decimate=args.no_decimate)
    print(final_df.head())
    print("\nClass counts:\n", final_df['label'].value_counts())
