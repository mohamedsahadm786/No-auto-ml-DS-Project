import numpy as np

THRESHOLDS = np.linspace(0.01, 0.99, 50)


def cost_at(y_true, y_prob, threshold, cost_fn, cost_fp):
    preds = (y_prob >= threshold).astype(int)
    fn = int(((y_true == 1) & (preds == 0)).sum())
    fp = int(((y_true == 0) & (preds == 1)).sum())
    return fn * cost_fn + fp * cost_fp


def optimize_threshold(y_true, y_prob, cost_fn, cost_fp):
    costs = np.array([cost_at(y_true, y_prob, t, cost_fn, cost_fp) for t in THRESHOLDS])
    min_cost = costs.min()

    # Several thresholds can tie (e.g. perfectly separated data); take the one nearest 0.5
    tied = THRESHOLDS[costs == min_cost]
    best_t = tied[np.argmin(np.abs(tied - 0.5))]

    return float(round(best_t, 4)), float(min_cost)
