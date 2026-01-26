from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer

def build_preprocessor(df, target_col):
    # Numeric columns (exclude target ONLY if present)
    num_cols = df.select_dtypes(include=["int64", "float64"]).columns
    if target_col in num_cols:
        num_cols = num_cols.drop(target_col)

    # Categorical columns (exclude target ONLY if present)
    cat_cols = df.select_dtypes(include=["object"]).columns
    if target_col in cat_cols:
        cat_cols = cat_cols.drop(target_col)

    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)
        ]
    )
