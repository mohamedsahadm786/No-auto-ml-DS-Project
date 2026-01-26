import re
from config import REDUNDANT_TOKENS

def tokenize_column(col_name):
    # Split snake_case and camelCase into tokens
    tokens = re.sub("([a-z])([A-Z])", r"\1 \2", col_name)
    tokens = re.split(r"[_\s]+", tokens.lower())
    return set(tokens)

def remove_redundant_columns(df, user_ignore_cols=None):
    if user_ignore_cols is None:
        user_ignore_cols = []

    drop_cols = []

    for col in df.columns:
        # User-explicit removal
        if col in user_ignore_cols:
            drop_cols.append(col)
            continue

        tokens = tokenize_column(col)

        # Drop if column token EXACTLY matches redundant token
        if tokens & REDUNDANT_TOKENS:
            drop_cols.append(col)
            continue

        # High uniqueness (IDs disguised)
        if df[col].nunique() / len(df) > 0.95:
            drop_cols.append(col)
            continue

        # Zero variance
        if df[col].nunique() == 1:
            drop_cols.append(col)

    return df.drop(columns=list(set(drop_cols)))
