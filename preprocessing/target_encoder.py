# Handles target variable encoding safely

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder


def _label(v):
    return str(v.item() if hasattr(v, "item") else v)


def encode_target(y: pd.Series, problem_type: str, positive_class=None):
    """
    Returns:
        y_encoded (numpy array)
        class_names: list where class_names[code] is the original label (None for regression)

    Binary: 1 = the positive class (the outcome the business wants to catch, e.g. fraud).
    It is the user's choice when given; otherwise 1 for a 0/1 target, else the rarer class.
    """
    if problem_type == "regression":
        return y.astype(float).to_numpy(), None

    if problem_type == "binary":
        labels = y.map(_label)
        values = labels.value_counts()
        if positive_class not in (None, ""):
            positive = str(positive_class)
            if positive not in values.index:
                raise ValueError(f"Positive class '{positive}' is not a value of the target")
        elif set(values.index) == {"0", "1"}:
            positive = "1"
        else:
            positive = values.idxmin()  # the rarer outcome (fraud, default, churn...)
        negative = next(v for v in values.index if v != positive)
        return (labels == positive).astype(int).to_numpy(), [negative, positive]

    le = LabelEncoder()
    y_encoded = le.fit_transform(y.map(_label))
    return np.asarray(y_encoded), [str(c) for c in le.classes_]
