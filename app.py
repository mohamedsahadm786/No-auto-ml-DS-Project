import logging
from collections import Counter

import numpy as np
import pandas as pd

from config import MAX_ROWS
from data.column_filter import remove_redundant_columns
from data.validator import validate_dataset
from decision.cost_optimizer import cost_at, optimize_threshold
from decision.metrics import binary_metrics, multiclass_metrics, regression_metrics
from llm.summarizer import generate_summary
from modeling.baseline import train_baseline
from modeling.main_model import train_main_model
from preprocessing.cleaner import clean_data
from preprocessing.encoder import build_preprocessor, split_feature_types
from preprocessing.target_encoder import encode_target
from split.splitter import order_by_time, split_indices
from visualization.plots import (
    plot_confusion,
    plot_cost_curve,
    plot_feature_importance,
    plot_regression_fit,
    plot_roc,
)

logger = logging.getLogger(__name__)


def load_table(path):
    """CSV or Excel (.xlsx) by file extension."""
    if str(path).lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path)
    return pd.read_csv(path, low_memory=False)


def top_features(model, preprocessor, original_cols, n=8):
    """Gradient Boosting importances, with one-hot columns summed back to their original column."""
    names = preprocessor.get_feature_names_out()
    totals = Counter()
    for name, imp in zip(names, model.feature_importances_):
        raw = name.split("__", 1)[1] if "__" in name else name
        # one-hot names are "<column>_<category>": map back to the longest matching column
        match = max((c for c in original_cols if raw == c or raw.startswith(f"{c}_")), key=len, default=raw)
        totals[match] += float(imp)
    total = sum(totals.values()) or 1.0
    return [{"feature": f, "importance": round(v / total, 4)} for f, v in totals.most_common(n)]


def run_pipeline(
    csv_path,
    target_col,
    problem_type,           # "binary", "multiclass", "regression"
    objective,
    cost_fn=None,
    cost_fp=None,
    ignore_cols=None,
    time_col=None,
    positive_class=None,
):
    if problem_type not in ("binary", "multiclass", "regression"):
        raise ValueError("Problem type must be binary, multiclass or regression")
    if problem_type == "binary":
        if cost_fn is None or cost_fp is None:
            raise ValueError("Enter both costs (false negative and false positive) for a binary problem")
        if cost_fn < 0 or cost_fp < 0:
            raise ValueError("Costs can't be negative")

    # Load dataset
    df = load_table(csv_path)
    rows_uploaded = len(df)

    # Validate
    validate_dataset(df, target_col, problem_type)

    # Exact duplicate records (checked before IDs are removed, so distinct records are kept)
    df = df.drop_duplicates().reset_index(drop=True)

    # Time-aware ordering (before any column is removed)
    df, time_cols = order_by_time(df, time_col)
    # A text/date time column only orders the rows; a numeric one (e.g. hour) stays a feature
    time_text_cols = [c for c in time_cols if c != target_col and not pd.api.types.is_numeric_dtype(df[c])]
    df = df.drop(columns=time_text_cols)

    # Remove redundant columns (never the target)
    df, dropped_cols = remove_redundant_columns(df, target_col, ignore_cols)

    # Clean
    df = clean_data(df, target_col)
    if len(df.columns) < 2:
        raise ValueError("No usable feature columns are left after removing IDs and empty columns")

    # Split X / y
    X = df.drop(columns=[target_col])
    y, class_names = encode_target(df[target_col], problem_type, positive_class)

    # Train / test split, then fit preprocessing on the training rows only
    train_idx, test_idx = split_indices(len(df), y, problem_type, time_ordered=bool(time_cols))
    X_train_raw, X_test_raw = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]

    if problem_type in ("binary", "multiclass") and len(np.unique(y_train)) < 2:
        raise ValueError("Training data contains only one class. Cannot train a classification model.")
    if problem_type == "binary" and len(np.unique(y_test)) < 2:
        raise ValueError("The test rows contain only one class, so the threshold can't be evaluated. "
                         "Try without a time column.")

    preprocessor = build_preprocessor(X_train_raw)
    X_train = preprocessor.fit_transform(X_train_raw)
    X_test = preprocessor.transform(X_test_raw)

    # Train models
    baseline = train_baseline(X_train, y_train, problem_type)
    main_model = train_main_model(X_train, y_train, problem_type)

    drivers = top_features(main_model, preprocessor, list(X.columns))
    num_cols, cat_cols = split_feature_types(X)

    results = {
        "problem_type": problem_type,
        "target": target_col,
        "rows_uploaded": rows_uploaded,
        "rows_used": len(df),
        "train_rows": len(train_idx),
        "test_rows": len(test_idx),
        "time_split": bool(time_cols),
        "features_used": num_cols + cat_cols,
        "dropped_columns": sorted(set(dropped_cols) | set(time_text_cols)),
        "top_features": drivers,
        "feature_plot": plot_feature_importance(drivers),
    }
    summary_context = {"objective": objective, "top_features": drivers}

    # Binary decision logic
    if problem_type == "binary":
        probs = main_model.predict_proba(X_test)[:, 1]
        base_probs = baseline.predict_proba(X_test)[:, 1]
        threshold, expected_cost = optimize_threshold(y_test, probs, cost_fn, cost_fp)
        default_cost = float(cost_at(y_test, probs, 0.5, cost_fn, cost_fp))
        at_best = binary_metrics(y_test, probs, threshold)
        positive_class = class_names[1]

        results.update({
            "threshold": threshold,
            "expected_cost": expected_cost,
            "default_cost": default_cost,
            "savings_vs_default": default_cost - expected_cost,
            "positive_class": positive_class,
            "negative_class": class_names[0],
            "positive_rate_test": float(np.mean(y_test == 1)),
            "metrics": {
                "model": {**binary_metrics(y_test, probs, 0.5), "at_optimal_threshold": at_best},
                "baseline": binary_metrics(y_test, base_probs, 0.5),
            },
            "roc_plot": plot_roc(y_test, probs, base_probs),
            "cost_curve": plot_cost_curve(y_test, probs, cost_fn, cost_fp, threshold),
            "confusion_plot": plot_confusion(
                y_test, (probs >= threshold).astype(int),
                labels=class_names,
                title=f"Confusion Matrix at threshold {threshold:.2f}",
            ),
        })
        summary_context.update({
            "threshold": threshold,
            "expected_cost": expected_cost,
            "default_cost": default_cost,
            "cost_fn": cost_fn,
            "cost_fp": cost_fp,
            "positive_class": positive_class,
            "caught": at_best["true_positives"],
            "missed": at_best["false_negatives"],
            "false_alarms": at_best["false_positives"],
            "roc_auc": results["metrics"]["model"]["roc_auc"],
            "baseline_roc_auc": results["metrics"]["baseline"]["roc_auc"],
        })

    elif problem_type == "multiclass":
        names = class_names
        preds = main_model.predict(X_test)
        base_preds = baseline.predict(X_test)
        metrics = multiclass_metrics(y_test, preds, names)
        results.update({
            "class_mapping": dict(enumerate(names)),
            "metrics": {
                "model": metrics,
                "baseline": {k: v for k, v in multiclass_metrics(y_test, base_preds, names).items()
                             if k in ("macro_f1", "accuracy")},
            },
            "class_distribution": {names[k]: int(v) for k, v in sorted(Counter(preds.tolist()).items())},
            "actual_distribution": {names[k]: int(v) for k, v in sorted(Counter(y_test.tolist()).items())},
            "confusion_plot": plot_confusion(y_test, preds, labels=names),
        })
        summary_context.update({
            "macro_f1": metrics["macro_f1"],
            "accuracy": metrics["accuracy"],
            "baseline_macro_f1": results["metrics"]["baseline"]["macro_f1"],
            "class_distribution": results["class_distribution"],
        })

    elif problem_type == "regression":
        preds = main_model.predict(X_test)
        base_preds = baseline.predict(X_test)
        metrics = regression_metrics(y_test, preds)
        order = np.argsort(preds)[::-1][:10]
        test_rows = X_test_raw.reset_index(drop=True)
        results.update({
            "mae": metrics["mae"],
            "rmse": metrics["rmse"],
            "metrics": {"model": metrics, "baseline": regression_metrics(y_test, base_preds)},
            "fit_plot": plot_regression_fit(y_test, preds),
            # Risk ranking: the 10 test rows with the highest predicted value
            "top_ranked": [
                {"rank": i + 1, "predicted": float(preds[j]), "actual": float(y_test[j]),
                 **{c: test_rows.iloc[j][c].item() if hasattr(test_rows.iloc[j][c], "item") else test_rows.iloc[j][c]
                    for c in list(test_rows.columns)[:6]}}
                for i, j in enumerate(order)
            ],
        })
        summary_context.update({
            **metrics,
            "baseline_mae": results["metrics"]["baseline"]["mae"],
            "target_mean": float(np.mean(y)),
        })

    results["summary"], results["summary_source"] = generate_summary(problem_type, summary_context)
    logger.info("Pipeline finished: %s on %s rows (max %s)", problem_type, len(df), MAX_ROWS)
    return results
