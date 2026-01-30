# returns.py
from domain.data_item import DataItem, DataType
from domain.result_objects.expenses import Expenses
from domain.result_objects.mortgage import Mortgage
from domain.result_objects.rental_income import RentalIncome
from domain.result_objects.investment import Investment

# Constants
DEFAULT_ANNUAL_APPRECIATION_RATE = 0.03  # 3% default annual property appreciation

class Returns:
    def __init__(self, rental_income: RentalIncome, investment: Investment, expenses: Expenses, mortgage: Mortgage):
        self.rental_income = rental_income
        self.investment = investment    
        self.expenses = expenses
        self.mortgage = mortgage
        self.annual_appreciation_rate = DEFAULT_ANNUAL_APPRECIATION_RATE

    @property
    def annual_cash_flow(self) -> float:
        return self.rental_income.annual_total - self.expenses.annual_total - self.mortgage.annual_payment

    @property
    def monthly_cash_flow(self) -> float:
        return self.annual_cash_flow / 12
    
    @property
    def annual_capital_appreciation(self) -> float:
        return self.annual_appreciation_rate * self.investment.purchase_price
    
    @property
    def annual_expenses(self) -> float:
        return self.expenses.annual_total + self.mortgage.annual_payment
    
    def get_data_items(self):
        """Returns list of DataItem objects for display"""
        return [
            DataItem("Monthly Cash Flow", self.monthly_cash_flow, DataType.CURRENCY),
            DataItem("Annual Cash Flow", self.annual_cash_flow, DataType.CURRENCY),
            DataItem("Capital Appreciation (~3%)", self.annual_capital_appreciation, DataType.CURRENCY),
            DataItem("Equity Build-Up", "*Ask a mortgage broker", DataType.TEXT),
        ]
    
    def get_executive_summary_items(self):
        """Returns executive summary DataItem objects"""
        return [
            DataItem("Annual Rental Income", self.rental_income.annual_total, DataType.CURRENCY),
            DataItem("Monthly Cash Flow", self.monthly_cash_flow, DataType.CURRENCY),
            DataItem("Upfront Costs", self.investment.upfront_costs, DataType.CURRENCY),
            DataItem("Annual Expenses", self.annual_expenses, DataType.CURRENCY),
            DataItem("Annual Cash Flow", self.annual_cash_flow, DataType.CURRENCY),
        ]
