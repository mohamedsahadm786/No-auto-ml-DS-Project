from sklearn.ensemble import (
    GradientBoostingClassifier,
    GradientBoostingRegressor
)

def train_main_model(X, y, problem_type):
    if problem_type in ["binary", "multiclass"]:
        model = GradientBoostingClassifier()
    else:
        model = GradientBoostingRegressor()

    model.fit(X, y)
    return model
