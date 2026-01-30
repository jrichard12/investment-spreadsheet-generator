# investment.py
from domain.data_item import DataItem, DataType

class Investment:
    def __init__(self, purchase_price: float, down_payment_rate: float, renovation_costs: float = 0.0):
        self.purchase_price = purchase_price
        self.down_payment_rate = down_payment_rate
        self.renovation_costs = renovation_costs

    @property
    def down_payment_amount(self) -> float:
        return self.purchase_price * self.down_payment_rate

    @property
    def loan_amount(self) -> float:
        return self.purchase_price - self.down_payment_amount
    
    @property
    def upfront_costs(self) -> float:
        """Total upfront cash required (down payment + renovations)."""
        return self.down_payment_amount + (self.renovation_costs or 0.0)
    
    def get_data_items(self):
        """Returns list of DataItem objects for display"""
        return [
            DataItem("Purchase Price", self.purchase_price, DataType.CURRENCY),
            DataItem("Down Payment", self.down_payment_amount, DataType.CURRENCY),
            DataItem("Loan Amount", self.loan_amount, DataType.CURRENCY),
            DataItem("Renovation Costs", self.renovation_costs, DataType.CURRENCY),
        ]
