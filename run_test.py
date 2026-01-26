from app import run_pipeline

results = run_pipeline(
    csv_path="synthetic_fraud_dataset.csv",
    target_col="is_fraud",
    problem_type="binary",      # "multiclass" or "regression"
    objective="Minimize Fraud Transaction",
    cost_fn=100000,
    cost_fp=10000,
    ignore_cols=["transaction_id"],
    time_col=None
)

print(results)
