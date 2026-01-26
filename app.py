import pandas as pd
from data.validator import validate_dataset
from data.column_filter import remove_redundant_columns
from preprocessing.cleaner import clean_data
from preprocessing.encoder import build_preprocessor
from split.splitter import split_data
from modeling.baseline import train_baseline
from modeling.main_model import train_main_model
from decision.cost_optimizer import optimize_threshold
from llm.summarizer import generate_summary
from preprocessing.target_encoder import encode_target
from decision.metrics import multiclass_metrics
from sklearn.metrics import mean_absolute_error, mean_squared_error
import numpy as np
from visualization.plots import (
    plot_roc,
    plot_cost_curve,
    plot_multiclass_confusion,
    plot_regression_fit
)


def run_pipeline(
    csv_path,
    target_col,
    problem_type,           # "binary", "multiclass", "regression"
    objective,
    cost_fn=None,
    cost_fp=None,
    ignore_cols=None,
    time_col=None
):
    # Load dataset
    df = pd.read_csv(csv_path)
    print("RAW data distribution:")
    print(df[target_col].value_counts())

    # Validate
    validate_dataset(df, target_col)

    # Remove redundant columns
    df = remove_redundant_columns(df, ignore_cols)
    print("After column removal:")
    print(df[target_col].value_counts())

    # Clean
    df = clean_data(df, target_col)
    print("After cleaning:")
    print(df[target_col].value_counts())

    # Split X / y
    X = df.drop(columns=[target_col])
    y_raw = df[target_col]

    # Encode target if categorical
    y, target_encoder = encode_target(y_raw)


    # Preprocess
    preprocessor = build_preprocessor(df, target_col)
    X_processed = preprocessor.fit_transform(X)

    # Train / test split
    X_train, X_test, y_train, y_test = split_data(X_processed, y, time_col)
    print("Train class distribution:", np.unique(y_train, return_counts=True))
    print("Test class distribution:", np.unique(y_test, return_counts=True))

    unique_classes = np.unique(y_train)

    if problem_type in ["binary", "multiclass"] and len(unique_classes) < 2:
        raise ValueError(
            f"Training data contains only one class: {unique_classes}. "
            "Cannot train classification model."
        )

    # Train models
    baseline = train_baseline(X_train, y_train, problem_type)
    main_model = train_main_model(X_train, y_train, problem_type)

    results = {}

    # Binary decision logic
    if problem_type == "binary":
        probs = main_model.predict_proba(X_test)[:, 1]
        threshold, expected_cost = optimize_threshold(
            y_test, probs, cost_fn, cost_fp
        )

        results["threshold"] = threshold
        results["expected_cost"] = expected_cost
        results["roc_plot"] = plot_roc(y_test, probs)
        results["cost_curve"] = plot_cost_curve(y_test, probs, cost_fn, cost_fp)
        summary_context = {
            "objective": objective,
            "threshold": threshold,
            "expected_cost": expected_cost,
            "cost_fn": cost_fn,
            "cost_fp": cost_fp,
            "top_features": "Derived from model importance"
        }

        results["summary"] = generate_summary("binary", summary_context)


    elif problem_type == "multiclass":
        preds = main_model.predict(X_test)
        probs = main_model.predict_proba(X_test)

        results["predicted_classes"] = preds
        results["class_probabilities"] = probs
        results["metrics"] = multiclass_metrics(y_test, preds)
        from collections import Counter

        results["confusion_plot"] = plot_multiclass_confusion(y_test, preds)
        results["class_distribution"] = dict(Counter(preds))

        summary_context = {
            "objective": objective,
            "macro_f1": results["metrics"]["macro_f1"],
            "class_distribution": results["class_distribution"],
            "top_features": "Derived from model importance"
        }

        results["summary"] = generate_summary("multiclass", summary_context)

        if target_encoder:
            results["class_mapping"] = dict(
                enumerate(target_encoder.classes_)
            )
    elif problem_type == "regression":
        preds = main_model.predict(X_test)

        mae = mean_absolute_error(y_test, preds)
        rmse = np.sqrt(mean_squared_error(y_test, preds))

        results["predictions"] = preds
        results["mae"] = mae
        results["rmse"] = rmse
        results["fit_plot"] = plot_regression_fit(y_test, preds)

        summary_context = {
            "objective": objective,
            "mae": mae,
            "rmse": rmse,
            "top_features": "Derived from model importance"
        }

        results["summary"] = generate_summary("regression", summary_context)

        # Risk ranking (descending)
        results["risk_ranking"] = np.argsort(preds)[::-1]


    return results
