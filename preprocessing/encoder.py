import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def split_feature_types(X: pd.DataFrame):
    """Numeric columns get scaled; everything else (text, category, bool) gets one-hot encoded."""
    num_cols = [
        c for c in X.columns
        if pd.api.types.is_numeric_dtype(X[c]) and not pd.api.types.is_bool_dtype(X[c])
    ]
    cat_cols = [c for c in X.columns if c not in num_cols]
    return num_cols, cat_cols


def build_preprocessor(X: pd.DataFrame):
    num_cols, cat_cols = split_feature_types(X)
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            # Rare categories are grouped so a high-cardinality text column can't explode the matrix
            ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", max_categories=30), cat_cols),
        ],
        sparse_threshold=0,
    )
