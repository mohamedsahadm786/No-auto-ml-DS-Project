import numpy as np

def optimize_threshold(y_true, y_prob, cost_fn, cost_fp):
    thresholds = np.linspace(0.01, 0.99, 50)
    best_t, min_cost = 0.5, float("inf")

    for t in thresholds:
        preds = (y_prob >= t).astype(int)
        fn = ((y_true == 1) & (preds == 0)).sum()
        fp = ((y_true == 0) & (preds == 1)).sum()
        cost = fn * cost_fn + fp * cost_fp

        if cost < min_cost:
            min_cost = cost
            best_t = t

    return best_t, min_cost
