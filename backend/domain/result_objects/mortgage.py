# mortgage.py
from domain.data_item import DataItem, DataType

class Mortgage:
    def __init__(self, loan_amount: float, annual_interest_rate: float, amortization_years: int):
        self.loan_amount = loan_amount
        self.annual_interest_rate = annual_interest_rate
        self.amortization_years = amortization_years
        self.monthly_interest_rate = annual_interest_rate / 12
        self.num_payments = amortization_years * 12

    @property
    def monthly_payment(self) -> float:
        if self.monthly_interest_rate == 0:
            return self.loan_amount / self.num_payments
        return (self.loan_amount * self.monthly_interest_rate) / (
            1 - (1 + self.monthly_interest_rate) ** -self.num_payments
        )

    @property
    def annual_payment(self) -> float:
        return self.monthly_payment * 12
    
    def get_data_items(self):
        """Returns list of DataItem objects for display"""
        return [
            DataItem("Mortgage Amount", self.loan_amount, DataType.CURRENCY),
            DataItem("Interest Rate", self.annual_interest_rate, DataType.PERCENT),
            DataItem("Loan Term", self.amortization_years, DataType.YEARS),
            DataItem("Payments Per Year", 12, DataType.NUMBER),
            DataItem("Total Payments", self.num_payments, DataType.NUMBER),
            DataItem("Payment Per Period", self.monthly_payment, DataType.CURRENCY),
        ]
