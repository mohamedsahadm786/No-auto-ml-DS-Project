def clean_data(df,target_col):
    # Remove duplicate rows
    df = df.drop_duplicates()

    for col in df.columns:
        missing_ratio = df[col].isnull().mean()

        # Drop columns with excessive missingness
        if missing_ratio > 0.4:
            df = df.drop(columns=[col])
            continue

        # Imputation
        if df[col].dtype in ["int64", "float64"]:
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])

    # IQR capping (not row removal)
    data = df.drop([target_col], axis = 1)
    numeric_cols = data.select_dtypes(include=["int64", "float64"]).columns
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        df[col] = df[col].clip(Q1 - 1.5 * IQR, Q3 + 1.5 * IQR)

    return df
