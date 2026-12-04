import pandas as pd


def clean_data(df, target_col):
    df = df.copy()

    # Rows without a target can't be learned from (never impute the target)
    df = df[df[target_col].notna()]

    for col in list(df.columns):
        if col == target_col:
            continue
        missing_ratio = df[col].isnull().mean()

        # Drop columns with excessive missingness
        if missing_ratio > 0.4:
            df = df.drop(columns=[col])
            continue

        # Imputation
        if df[col].isnull().any():
            if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(df[col].mode()[0])

    # IQR capping (not row removal) on numeric features only
    for col in df.columns:
        if col == target_col:
            continue
        s = df[col]
        if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s) and s.nunique() > 2:
            q1, q3 = s.quantile(0.25), s.quantile(0.75)
            iqr = q3 - q1
            if iqr > 0:
                df[col] = s.clip(q1 - 1.5 * iqr, q3 + 1.5 * iqr)

    return df.reset_index(drop=True)
