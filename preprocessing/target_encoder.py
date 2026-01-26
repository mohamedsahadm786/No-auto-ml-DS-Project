# Handles target variable encoding safely

from sklearn.preprocessing import LabelEncoder


def encode_target(y):
    """
    Encodes target variable if categorical.
    Returns:
        y_encoded
        label_encoder (None if not used)
    """
    if y.dtype == "object":
        le = LabelEncoder()
        y_encoded = le.fit_transform(y)
        return y_encoded, le

    # Numeric target – no encoding needed
    return y.values, None
