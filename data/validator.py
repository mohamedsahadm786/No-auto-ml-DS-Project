def validate_dataset(df, target_col):
    # Ensure target exists
    if target_col not in df.columns:
        raise ValueError("Target column not found")

    # Ensure dataset size
    if df.shape[0] < 300:
        raise ValueError("Dataset too small for reliable modeling")

    # Ensure target variability
    if df[target_col].nunique() < 2:
        raise ValueError("Target column has no variability")
