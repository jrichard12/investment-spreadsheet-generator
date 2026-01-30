# domain/inputs.py
from dataclasses import dataclass

@dataclass(frozen=True)
class InvestmentInputs:
    # Property
    purchase_price: float
    down_payment_rate: float
    renovation_costs: float

    # Mortgage
    annual_interest_rate: float
    amortization_years: int

    # Rental income
    monthly_rent: dict[str, float]
    vacancy_rate: float
    months_occupied: int

    # Expenses (annual)
    annual_expenses: dict[str, float]
