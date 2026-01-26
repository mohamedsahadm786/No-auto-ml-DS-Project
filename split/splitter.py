
from sklearn.model_selection import train_test_split
import numpy as np

def split_data(X, y, time_col=None):
    # Time-aware split if time column exists
    if time_col and time_col in X.columns:
        data = X.copy()
        data["target"] = y
        data = data.sort_values(time_col)

        split_idx = int(len(data) * 0.8)
        return (
            data.iloc[:split_idx].drop(columns=["target"]),
            data.iloc[split_idx:].drop(columns=["target"]),
            data.iloc[:split_idx]["target"],
            data.iloc[split_idx:]["target"]
        )

    # Default random split
    unique_classes, counts = np.unique(y, return_counts=True)

    # Classification safety check
    if len(unique_classes) > 1:
        if counts.min() < 5:
            raise ValueError(
                "Too few samples in minority class to train a reliable model."
            )
        stratify = y
    else:
        stratify = None  # regression or degenerate case

    return train_test_split(
        X,
        y,
        test_size=0.2,
        stratify=stratify,
        random_state=42
    )
