from sklearn.ensemble import (
    GradientBoostingClassifier,
    GradientBoostingRegressor
)


def train_main_model(X, y, problem_type):
    # Fixed random_state: the same data and settings always give the same model and threshold
    if problem_type in ["binary", "multiclass"]:
        model = GradientBoostingClassifier(random_state=42)
    else:
        model = GradientBoostingRegressor(random_state=42)

    model.fit(X, y)
    return model
