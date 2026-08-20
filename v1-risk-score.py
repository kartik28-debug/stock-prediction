# feature engineering part 
"""
Investment Risk Score Engine
-----------------------------
Converts raw user inputs (demographics + questionnaire answers) into
engineered features, then combines them into a Risk Capacity score,
a Risk Tolerance score, and a final blended Risk Score (0-100).

No ML required — this is a transparent, explainable weighted model,
matching how real suitability assessments (FINRA/SEBI-style) work.
"""

from dataclasses import dataclass
from typing import Literal
import math


# ---------------------------------------------------------------------------
# 1. INPUT SCHEMA — raw values collected from the user
# ---------------------------------------------------------------------------

@dataclass
class UserProfile:
    age: int
    monthly_salary: float
    savings: float
    existing_debt: float              # total outstanding loan/credit card debt
    monthly_expenses: float           # essential monthly expenses
    buffer_fund: float                # emergency fund amount
    dependents: int
    expected_retirement_age: int

    # Questionnaire answers
    market_experience: Literal["none", "beginner", "intermediate", "expert"]
    loss_reaction: Literal["sell_all", "sell_some", "hold", "buy_more"]
    investment_horizon_years: float   # "when will you need this money?"


# ---------------------------------------------------------------------------
# 2. HELPER — generic normalizer
# ---------------------------------------------------------------------------

def clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def minmax_scale(value: float, min_val: float, max_val: float) -> float:
    """Scale value into 0-100 range given expected bounds."""
    if max_val == min_val:
        return 50.0
    scaled = (value - min_val) / (max_val - min_val) * 100
    return clamp(scaled)


# ---------------------------------------------------------------------------
# 3. FEATURE ENGINEERING — one function per derived feature
# ---------------------------------------------------------------------------

def age_score(age: int) -> float:
    """Younger -> more capacity to take risk. Floors out after 65."""
    return minmax_scale(65 - age, 0, 45)  # assumes working range ~20-65


def income_score(monthly_salary: float) -> float:
    """Log-transform income (long-tailed) then scale."""
    log_income = math.log1p(monthly_salary)
    # Calibrate bounds to your currency/market — example uses INR monthly salary
    return minmax_scale(log_income, math.log1p(10_000), math.log1p(500_000))


def debt_score(existing_debt: float, monthly_salary: float) -> float:
    """Debt-to-income ratio. Lower ratio -> higher score (more capacity)."""
    annual_income = monthly_salary * 12
    if annual_income == 0:
        return 0.0
    dti = existing_debt / annual_income
    # dti of 0 -> 100, dti of 3+ -> 0
    return minmax_scale(3 - dti, 0, 3)


def dependents_score(dependents: int) -> float:
    """More dependents -> lower capacity."""
    return minmax_scale(5 - dependents, 0, 5)


def buffer_fund_score(buffer_fund: float, monthly_expenses: float) -> float:
    """
    Buffer fund ratio = buffer_fund / monthly_expenses (in months of runway).
    <3 months = low capacity, 3-6 = medium, 6+ = high.
    """
    if monthly_expenses == 0:
        return 50.0
    ratio_months = buffer_fund / monthly_expenses
    return minmax_scale(ratio_months, 0, 6)


def horizon_score(years: float) -> float:
    """Longer investment horizon -> more capacity to ride out volatility."""
    return minmax_scale(years, 0, 15)


def years_to_retirement_score(age: int, expected_retirement_age: int) -> float:
    years_left = max(0, expected_retirement_age - age)
    return minmax_scale(years_left, 0, 35)


def experience_score(level: str) -> float:
    mapping = {"none": 10, "beginner": 40, "intermediate": 70, "expert": 100}
    return mapping.get(level, 50)


def loss_reaction_score(reaction: str) -> float:
    """Strongest tolerance signal — how they'd behave, not just say."""
    mapping = {"sell_all": 0, "sell_some": 35, "hold": 70, "buy_more": 100}
    return mapping.get(reaction, 50)


def investable_surplus(savings: float, buffer_fund: float) -> float:
    """Money available to invest AFTER protecting the emergency buffer."""
    return max(0.0, savings - buffer_fund)


# ---------------------------------------------------------------------------
# 4. COMPOSITE SCORES
# ---------------------------------------------------------------------------

# Tune these weights based on your product's philosophy / backtested data later
CAPACITY_WEIGHTS = {
    "age": 0.15,
    "income": 0.20,
    "debt": 0.15,
    "dependents": 0.10,
    "buffer": 0.20,
    "horizon": 0.10,
    "years_to_retirement": 0.10,
}

TOLERANCE_WEIGHTS = {
    "experience": 0.40,
    "loss_reaction": 0.60,
}


def compute_capacity_score(profile: UserProfile) -> dict:
    components = {
        "age": age_score(profile.age),
        "income": income_score(profile.monthly_salary),
        "debt": debt_score(profile.existing_debt, profile.monthly_salary),
        "dependents": dependents_score(profile.dependents),
        "buffer": buffer_fund_score(profile.buffer_fund, profile.monthly_expenses),
        "horizon": horizon_score(profile.investment_horizon_years),
        "years_to_retirement": years_to_retirement_score(
            profile.age, profile.expected_retirement_age
        ),
    }
    total = sum(components[k] * CAPACITY_WEIGHTS[k] for k in components)
    return {"total": clamp(total), "components": components}


def compute_tolerance_score(profile: UserProfile) -> dict:
    components = {
        "experience": experience_score(profile.market_experience),
        "loss_reaction": loss_reaction_score(profile.loss_reaction),
    }
    total = sum(components[k] * TOLERANCE_WEIGHTS[k] for k in components)
    return {"total": clamp(total), "components": components}


def classify(score: float) -> str:
    if score < 34:
        return "Conservative"
    elif score < 67:
        return "Moderate"
    return "Aggressive"


# ---------------------------------------------------------------------------
# 5. FINAL RISK SCORE
# ---------------------------------------------------------------------------

def compute_risk_score(profile: UserProfile, method: str = "min") -> dict:
    """
    method:
      - "average": 0.5 * capacity + 0.5 * tolerance
      - "min": take the more conservative of the two (safer default)
    """
    capacity = compute_capacity_score(profile)
    tolerance = compute_tolerance_score(profile)

    if method == "average":
        final = 0.5 * capacity["total"] + 0.5 * tolerance["total"]
    else:  # "min" -> conservative blend
        final = min(capacity["total"], tolerance["total"])

    # Hard safety gate: don't let buffer-fund-less users get an aggressive score
    buffer_ratio = (
        profile.buffer_fund / profile.monthly_expenses
        if profile.monthly_expenses else 0
    )
    gated = buffer_ratio < 1  # less than 1 month of runway
    if gated:
        final = min(final, 30)  # force into Conservative range

    surplus = investable_surplus(profile.savings, profile.buffer_fund)

    return {
        "capacity_score": round(capacity["total"], 1),
        "capacity_breakdown": {k: round(v, 1) for k, v in capacity["components"].items()},
        "tolerance_score": round(tolerance["total"], 1),
        "tolerance_breakdown": {k: round(v, 1) for k, v in tolerance["components"].items()},
        "final_risk_score": round(final, 1),
        "risk_category": classify(final),
        "investable_surplus": round(surplus, 2),
        "safety_gate_applied": gated,
    }


# ---------------------------------------------------------------------------
# 6. EXAMPLE USAGE
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    retired_woman = UserProfile(
        age=70,
        monthly_salary=0,
        savings=2_000_000,
        existing_debt=0,
        monthly_expenses=40_000,
        buffer_fund=400_000,
        dependents=0,
        expected_retirement_age=60,
        market_experience="beginner",
        loss_reaction="sell_all",
        investment_horizon_years=3,
    )

    earning_man = UserProfile(
        age=30,
        monthly_salary=120_000,
        savings=800_000,
        existing_debt=200_000,
        monthly_expenses=50_000,
        buffer_fund=150_000,
        dependents=1,
        expected_retirement_age=60,
        market_experience="intermediate",
        loss_reaction="hold",
        investment_horizon_years=10,
    )

    import json
    print("Retired woman:\n", json.dumps(compute_risk_score(retired_woman), indent=2))
    print("\nEarning man:\n", json.dumps(compute_risk_score(earning_man), indent=2))