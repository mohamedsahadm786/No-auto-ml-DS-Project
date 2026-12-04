import pandas as pd

from config import MAX_ROWS, MIN_ROWS


def validate_dataset(df, target_col, problem_type):
    # Ensure target exists
    if target_col not in df.columns:
        raise ValueError(f"Target column '{target_col}' not found in the file")

    # Ensure dataset size
    if df.shape[0] < MIN_ROWS:
        raise ValueError(f"Dataset too small for reliable modeling ({df.shape[0]} rows, need at least {MIN_ROWS})")
    if df.shape[0] > MAX_ROWS:
        raise ValueError(f"Dataset too large for this demo server ({df.shape[0]:,} rows, maximum {MAX_ROWS:,})")

    # Ensure target variability
    y = df[target_col].dropna()
    n_classes = y.nunique()
    if n_classes < 2:
        raise ValueError("Target column has no variability")

    # Ensure the problem type fits the target
    if problem_type == "binary" and n_classes != 2:
        raise ValueError(
            f"'{target_col}' has {n_classes} different values; binary needs exactly 2. "
            "Choose multiclass or regression instead."
        )
    if problem_type == "multiclass" and n_classes > 50:
        raise ValueError(
            f"'{target_col}' has {n_classes} different values, too many for multiclass. "
            "Is this a regression problem?"
        )
    if problem_type == "regression" and not pd.api.types.is_numeric_dtype(y):
        raise ValueError(f"'{target_col}' is not numeric, so it can't be used for regression")
