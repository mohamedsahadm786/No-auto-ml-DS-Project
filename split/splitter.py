import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from config import TEST_SIZE


def order_by_time(df: pd.DataFrame, time_cols):
    """Sort rows by the user's time column(s) so the test set is the most recent 20%."""
    cols = [c for c in (time_cols or []) if c in df.columns]
    if not cols:
        return df, []
    keys = pd.DataFrame(index=df.index)
    for c in cols:
        parsed = df[c]
        if not pd.api.types.is_numeric_dtype(parsed):
            parsed = pd.to_datetime(parsed, errors="coerce", format="mixed")
        keys[c] = parsed
    order = keys.sort_values(cols, kind="stable", na_position="first").index
    return df.loc[order].reset_index(drop=True), cols


def split_indices(n_rows, y, problem_type, time_ordered=False):
    """Row indices for train / test."""
    idx = np.arange(n_rows)

    # Time-aware split: train on the past, test on the most recent rows
    if time_ordered:
        cut = int(n_rows * (1 - TEST_SIZE))
        return idx[:cut], idx[cut:]

    stratify = None
    if problem_type in ("binary", "multiclass"):
        _, counts = np.unique(y, return_counts=True)
        if counts.min() < 5:
            raise ValueError("Too few samples in minority class to train a reliable model (need at least 5).")
        stratify = y

    return train_test_split(idx, test_size=TEST_SIZE, stratify=stratify, random_state=42)
