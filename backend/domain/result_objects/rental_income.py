# rental_income.py
from domain.data_item import DataItem, DataType

class RentalIncome:
    def __init__(self, units: dict):
        """
        units: dict of unit_name -> dict with keys:
            - monthly_rent: float
            - vacancy_rate: float (0-1)
            - months_occupied: int
        """
        self.units = units

    @property
    def monthly_total(self) -> float:
        total = 0
        for u in self.units.values():
            total += u['monthly_rent'] * (1 - u['vacancy_rate'])
        return total

    @property
    def annual_total(self) -> float:
        total = 0
        for u in self.units.values():
            total += u['monthly_rent'] * (1 - u['vacancy_rate']) * u['months_occupied']
        return total
    
    def get_data_items(self):
        """Returns list of DataItem objects for display"""
        items = []
        for unit_name, data in self.units.items():
            # Show raw monthly rent (do not reflect vacancy)
            items.append(DataItem(unit_name.title(), data['monthly_rent'], DataType.CURRENCY))
        return items
