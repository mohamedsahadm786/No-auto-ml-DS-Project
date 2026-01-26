from llm.client import call_gpt4

def generate_summary(problem_type: str, context: dict) -> str:
    if problem_type == "binary":
        prompt = f"""
You are advising a financial risk team.

BUSINESS OBJECTIVE:
{context['objective']}

MODEL DECISION:
- Optimal threshold: {context['threshold']}
- Expected business cost: {context['expected_cost']}

COST ASSUMPTIONS:
- False Negative Cost: {context['cost_fn']}
- False Positive Cost: {context['cost_fp']}

MODEL INSIGHTS:
- Key drivers: {context['top_features']}

Explain WHY this threshold was chosen, what trade-offs were evaluated,
and what action the business should take.
"""

    elif problem_type == "multiclass":
        prompt = f"""
You are advising a risk analytics team.

BUSINESS OBJECTIVE:
{context['objective']}

MULTI-CLASS RESULTS:
- Macro F1 Score: {context['macro_f1']}
- Class distribution: {context['class_distribution']}

MODEL INSIGHTS:
- Key drivers: {context['top_features']}

Explain how customers are segmented into risk bands,
how this segmentation should be used by the business,
and any limitations.
"""

    elif problem_type == "regression":
        prompt = f"""
You are advising a finance team.

BUSINESS OBJECTIVE:
{context['objective']}

REGRESSION RESULTS:
- Mean Absolute Error (MAE): {context['mae']}
- Root Mean Squared Error (RMSE): {context['rmse']}

MODEL INSIGHTS:
- Key drivers: {context['top_features']}

Explain what these predictions represent,
how they should be used for prioritization or risk ranking,
and what the errors imply.
"""

    else:
        raise ValueError("Unsupported problem type")

    return call_gpt4(prompt)
