import re

import pandas as pd

from config import REDUNDANT_TOKENS


def tokenize_column(col_name):
    # Split snake_case and camelCase into tokens
    tokens = re.sub("([a-z])([A-Z])", r"\1 \2", str(col_name))
    tokens = re.split(r"[_\s]+", tokens.lower())
    return set(tokens)


def _looks_like_id(series: pd.Series) -> bool:
    """
    A column that is (almost) unique per row AND looks like an identifier:
    text codes, or whole numbers that count up like a row number.
    Continuous measurements (amounts, scores) are naturally unique and are kept.
    """
    n = len(series)
    if n == 0 or series.nunique() / n <= 0.95:
        return False
    if pd.api.types.is_float_dtype(series) or pd.api.types.is_bool_dtype(series):
        return False
    if pd.api.types.is_integer_dtype(series):
        span = series.max() - series.min() + 1
        return span <= 1.5 * n  # dense range of integers = a counter / row id
    return True  # text that is unique per row (codes, UUIDs, names)


def remove_redundant_columns(df, target_col, user_ignore_cols=None):
    """Returns the filtered frame and the list of dropped columns. Never drops the target."""
    user_ignore_cols = set(user_ignore_cols or [])
    drop_cols = []

    for col in df.columns:
        if col == target_col:
            continue

        # User-explicit removal
        if col in user_ignore_cols:
            drop_cols.append(col)
            continue

        # Drop if column token EXACTLY matches redundant token
        if tokenize_column(col) & REDUNDANT_TOKENS:
            drop_cols.append(col)
            continue

        # High uniqueness (IDs disguised)
        if _looks_like_id(df[col]):
            drop_cols.append(col)
            continue

        # Zero variance
        if df[col].nunique(dropna=False) <= 1:
            drop_cols.append(col)

    return df.drop(columns=drop_cols), drop_cols
