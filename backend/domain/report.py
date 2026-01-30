from datetime import datetime

class InvestmentReport:
    """
    Container for all sections of an investment report.
    Holds references to calculation objects and any metadata for the report.
    """
    def __init__(self, title: str, investment, mortgage, expenses, rental_income, returns, realtor_info=None):
        self.title = title
        self.investment = investment
        self.mortgage = mortgage
        self.expenses = expenses
        self.rental_income = rental_income
        self.returns = returns
        self.realtor_info = realtor_info
        self.generated_at = datetime.now()

    def get_sections(self):
        """
        Returns the sections in order for the Excel generator.
        Could be a list of tuples: (section_name, section_object)
        """
        return [
            ("Executive Summary", self.returns),  # cash flow / high-level metrics
            ("Investment Overview", self.investment),
            ("Mortgage Details", self.mortgage),
            ("Annual Expenses", self.expenses),
            ("Rental Potential", self.rental_income),
            ("Financial Results", self.returns)
        ]
