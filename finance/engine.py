"""Film Finance Engine — Estimates vs actuals, cash flow, and scenario modelling."""

from typing import Any


def build_financial_summary(
    estimated_budget: float,
    actual_spend: float = 0.0,
    currency: str = "INR",
) -> dict[str, Any]:
    variance = round(estimated_budget - actual_spend, 2)
    return {
        "currency": currency,
        "estimated_budget": round(estimated_budget, 2),
        "estimated_budget_label": "ESTIMATE",
        "actual_spend": round(actual_spend, 2),
        "actual_spend_label": "ACTUAL",
        "remaining_variance": variance,
        "over_budget": variance < 0,
    }
