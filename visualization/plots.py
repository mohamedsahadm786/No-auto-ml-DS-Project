import base64
import io

import matplotlib

matplotlib.use("Agg")  # headless server: render to PNG, no display

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import seaborn as sns  # noqa: E402
from sklearn.metrics import auc, confusion_matrix, roc_curve  # noqa: E402

from decision.cost_optimizer import THRESHOLDS, cost_at  # noqa: E402


def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=110)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return img_base64


def plot_roc(y_true, y_prob, y_prob_baseline=None):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    ax.plot(fpr, tpr, lw=2, label=f"Gradient Boosting (AUC = {auc(fpr, tpr):.3f})")
    if y_prob_baseline is not None:
        bfpr, btpr, _ = roc_curve(y_true, y_prob_baseline)
        ax.plot(bfpr, btpr, lw=1.5, alpha=0.8, label=f"Logistic baseline (AUC = {auc(bfpr, btpr):.3f})")
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("ROC Curve")
    ax.legend(loc="lower right")
    return fig_to_base64(fig)


def plot_cost_curve(y_true, y_prob, cost_fn, cost_fp, best_threshold=None):
    costs = [cost_at(y_true, y_prob, t, cost_fn, cost_fp) for t in THRESHOLDS]
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(THRESHOLDS, costs, lw=2)
    if best_threshold is not None:
        best_cost = cost_at(y_true, y_prob, best_threshold, cost_fn, cost_fp)
        ax.axvline(best_threshold, color="green", linestyle="--", lw=1)
        ax.scatter([best_threshold], [best_cost], color="green", zorder=3,
                   label=f"Optimal threshold {best_threshold:.2f}")
        default_cost = cost_at(y_true, y_prob, 0.5, cost_fn, cost_fp)
        ax.scatter([0.5], [default_cost], color="red", zorder=3, label="Default threshold 0.50")
        ax.legend()
    ax.set_xlabel("Threshold")
    ax.set_ylabel("Expected Cost")
    ax.set_title("Cost Curve")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    return fig_to_base64(fig)


def plot_confusion(y_true, y_pred, labels=None, title="Confusion Matrix"):
    cm = confusion_matrix(y_true, y_pred)
    size = max(4.5, 0.6 * len(cm) + 3)
    fig, ax = plt.subplots(figsize=(size, size * 0.8))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax, cbar=False,
                xticklabels=labels if labels is not None else "auto",
                yticklabels=labels if labels is not None else "auto")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(title)
    return fig_to_base64(fig)


# Kept for compatibility with the original API
def plot_multiclass_confusion(y_true, y_pred, labels=None):
    return plot_confusion(y_true, y_pred, labels)


def plot_regression_fit(y_true, y_pred):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.scatter(y_true, y_pred, alpha=0.4, s=12)
    lo, hi = float(np.min(y_true)), float(np.max(y_true))
    ax.plot([lo, hi], [lo, hi], linestyle="--", color="grey", label="Perfect prediction")
    ax.set_xlabel("Actual")
    ax.set_ylabel("Predicted")
    ax.set_title("Regression Fit")
    ax.legend()
    return fig_to_base64(fig)


def plot_feature_importance(top_features):
    names = [f["feature"] for f in top_features][::-1]
    values = [f["importance"] for f in top_features][::-1]
    fig, ax = plt.subplots(figsize=(6, 0.4 * len(names) + 1.2))
    ax.barh(names, values, color="#4c78a8")
    ax.set_xlabel("Share of the model's importance")
    ax.set_title("Top drivers (Gradient Boosting)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    return fig_to_base64(fig)
