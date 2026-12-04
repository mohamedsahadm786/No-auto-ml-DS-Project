import logging

from llm.client import call_gpt4, llm_available

logger = logging.getLogger(__name__)


def _drivers(context):
    feats = context.get("top_features") or []
    if isinstance(feats, str):
        return feats
    return ", ".join(f"{f['feature']} ({f['importance']:.0%})" for f in feats[:5]) or "not available"


def build_prompt(problem_type: str, context: dict) -> str:
    if problem_type == "binary":
        return f"""
You are advising a financial risk team.

BUSINESS OBJECTIVE:
{context['objective']}

MODEL DECISION:
- Positive class (what the model flags): {context.get('positive_class')}
- Optimal threshold: {context['threshold']}
- Expected business cost at that threshold (test set): {context['expected_cost']:,.0f}
- Cost at the default 0.5 threshold: {context.get('default_cost', 0):,.0f}
- At the optimal threshold: {context.get('caught')} positives caught, {context.get('missed')} missed, {context.get('false_alarms')} false alarms
- ROC-AUC: {context.get('roc_auc', 0):.3f} (logistic baseline {context.get('baseline_roc_auc', 0):.3f})

COST ASSUMPTIONS:
- False Negative Cost: {context['cost_fn']}
- False Positive Cost: {context['cost_fp']}

MODEL INSIGHTS:
- Key drivers: {_drivers(context)}

Explain WHY this threshold was chosen, what trade-offs were evaluated,
and what action the business should take. Use short Markdown sections.
"""

    if problem_type == "multiclass":
        return f"""
You are advising a risk analytics team.

BUSINESS OBJECTIVE:
{context['objective']}

MULTI-CLASS RESULTS:
- Macro F1 Score: {context['macro_f1']:.3f} (logistic baseline {context.get('baseline_macro_f1', 0):.3f})
- Accuracy: {context.get('accuracy', 0):.3f}
- Predicted class distribution (test set): {context['class_distribution']}

MODEL INSIGHTS:
- Key drivers: {_drivers(context)}

Explain how customers are segmented into risk bands,
how this segmentation should be used by the business,
and any limitations. Use short Markdown sections.
"""

    if problem_type == "regression":
        return f"""
You are advising a finance team.

BUSINESS OBJECTIVE:
{context['objective']}

REGRESSION RESULTS:
- Mean Absolute Error (MAE): {context['mae']:,.3f} (linear baseline {context.get('baseline_mae', 0):,.3f})
- Root Mean Squared Error (RMSE): {context['rmse']:,.3f}
- R squared: {context.get('r2', 0):.3f}
- Target average: {context.get('target_mean', 0):,.3f}

MODEL INSIGHTS:
- Key drivers: {_drivers(context)}

Explain what these predictions represent,
how they should be used for prioritization or risk ranking,
and what the errors imply. Use short Markdown sections.
"""

    raise ValueError("Unsupported problem type")


def fallback_summary(problem_type: str, context: dict) -> str:
    """Plain summary from the numbers, used when no LLM key is set or the LLM call fails."""
    drivers = _drivers(context)
    if problem_type == "binary":
        saving = context.get("default_cost", 0) - context["expected_cost"]
        return (
            f"### Decision\nFlag a case as **{context.get('positive_class')}** when the model's probability is at least "
            f"**{context['threshold']:.2f}**.\n\n"
            f"### Why this threshold\nA missed case costs {context['cost_fn']:,.0f} and a false alarm costs "
            f"{context['cost_fp']:,.0f}. On the test set this threshold gives the lowest total cost "
            f"(**{context['expected_cost']:,.0f}**), {saving:,.0f} less than the default 0.5 threshold. "
            f"It catches {context.get('caught')} cases, misses {context.get('missed')} and raises "
            f"{context.get('false_alarms')} false alarms.\n\n"
            f"### Key drivers\n{drivers}"
        )
    if problem_type == "multiclass":
        return (
            f"### Result\nMacro F1 is **{context['macro_f1']:.3f}** (accuracy {context.get('accuracy', 0):.1%}). "
            f"Predicted classes on the test set: {context['class_distribution']}.\n\n"
            f"### Key drivers\n{drivers}"
        )
    return (
        f"### Result\nPredictions are off by **{context['mae']:,.2f}** on average (RMSE {context['rmse']:,.2f}, "
        f"R² {context.get('r2', 0):.3f}). Use the ranking to prioritise the highest predicted values first.\n\n"
        f"### Key drivers\n{drivers}"
    )


def generate_summary(problem_type: str, context: dict) -> tuple[str, str]:
    """Returns (summary markdown, source) where source is 'llm' or 'rules'."""
    prompt = build_prompt(problem_type, context)
    if llm_available():
        try:
            return call_gpt4(prompt), "llm"
        except Exception as exc:  # noqa: BLE001 - the explanation is optional, the results are not
            logger.warning("LLM summary failed, using the rule-based summary: %s", exc)
    return fallback_summary(problem_type, context), "rules"
