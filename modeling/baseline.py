from sklearn.linear_model import LogisticRegression, LinearRegression

def train_baseline(X, y, problem_type):
    if problem_type in ["binary", "multiclass"]:
        model = LogisticRegression(
            max_iter=1000,
            class_weight="balanced"
        )
    else:
        model = LinearRegression()

    model.fit(X, y)
    return model



