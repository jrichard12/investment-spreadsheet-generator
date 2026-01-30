"""
Investment Report Engine
Orchestrates the creation of investment analysis reports by coordinating domain objects.
"""

from domain.result_objects.investment import Investment
from domain.result_objects.mortgage import Mortgage
from domain.result_objects.expenses import Expenses
from domain.result_objects.rental_income import RentalIncome
from domain.result_objects.returns import Returns
from domain.report import InvestmentReport


class ReportEngine:
    """
    Main engine for creating investment reports.
    Takes raw input data and produces structured report objects.
    """
    
    def __init__(self, inputs: dict):
        """
        Args:
            inputs (dict): Raw input data containing:
                - purchase_price: float
                - down_payment: float (percentage, e.g., 0.20 for 20%)
                - interest_rate: float (annual rate, e.g., 0.035 for 3.5%)
                - amortization_period: int (years)
                - expenses: dict of expense_name -> amount
                - rental_potential: dict with 'units' containing unit data
        """
        self.inputs = inputs
        
        # Create domain objects
        self.investment = self._create_investment()
        self.mortgage = self._create_mortgage()
        self.expenses = self._create_expenses()
        self.rental_income = self._create_rental_income()
        self.returns = self._create_returns()
    
    def _create_investment(self) -> Investment:
        """Create Investment domain object"""
        return Investment(
            purchase_price=self.inputs["purchase_price"],
            down_payment_rate=self.inputs["down_payment"],
            renovation_costs=self.inputs.get("renovation_costs", 0.0)
        )
    
    def _create_mortgage(self) -> Mortgage:
        """Create Mortgage domain object"""
        return Mortgage(
            loan_amount=self.investment.loan_amount,
            annual_interest_rate=self.inputs["interest_rate"],
            amortization_years=self.inputs["amortization_period"]
        )
    
    def _create_expenses(self) -> Expenses:
        """Create Expenses domain object"""
        return Expenses(
            expenses=self.inputs["expenses"],
            purchase_price=self.inputs["purchase_price"]
        )
    
    def _create_rental_income(self) -> RentalIncome:
        """Create RentalIncome domain object"""
        return RentalIncome(
            units=self.inputs["rental_potential"]["units"]
        )
    
    def _create_returns(self) -> Returns:
        """Create Returns domain object"""
        return Returns(
            investment=self.investment,
            rental_income=self.rental_income,
            expenses=self.expenses,
            mortgage=self.mortgage
        )
    
    def create_report(self, title: str = "Investment Property Analysis", realtor_info: dict = None) -> InvestmentReport:
        """
        Create a complete investment report.
        
        Args:
            title (str): Report title
            realtor_info (dict): Optional realtor contact information
            
        Returns:
            InvestmentReport: Complete report with all sections
        """
        return InvestmentReport(
            title=title,
            investment=self.investment,
            mortgage=self.mortgage,
            expenses=self.expenses,
            rental_income=self.rental_income,
            returns=self.returns,
            realtor_info=realtor_info
        )


def create_report_from_inputs(inputs: dict, realtor_info: dict = None) -> InvestmentReport:
    """
    Convenience function to create a report from raw inputs.
    
    Args:
        inputs (dict): Investment input parameters
        realtor_info (dict): Optional realtor contact information
        
    Returns:
        InvestmentReport: Complete investment report
    """
    engine = ReportEngine(inputs)
    return engine.create_report(realtor_info=realtor_info)
