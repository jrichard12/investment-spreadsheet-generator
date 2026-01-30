# expenses.py
from domain.data_item import DataItem, DataType

class Expenses:
    def __init__(self, expenses: dict, purchase_price: float):
        """
        expenses: dict of name -> value
        If value is <1, treat as percentage of purchase price
        """
        self.expenses = expenses
        self.purchase_price = purchase_price

    @property
    def annual_total(self) -> float:
        total = 0
        for value in self.expenses.values():
            if 0 < value < 1:  # percentage-based expense
                total += self.purchase_price * value
            else:
                total += value
        return total
    
    def get_data_items(self):
        """Returns list of DataItem objects for display"""
        items = []
        for name, value in self.expenses.items():
            amount = self.purchase_price * value if 0 < value < 1 else value
            items.append(DataItem(name.replace("_", " ").title(), amount, DataType.CURRENCY))
        
        items.append(DataItem("TOTAL", self.annual_total, DataType.CURRENCY))
        return items
