from enum import Enum

class DataType(Enum):
    CURRENCY = "currency"
    PERCENT = "percent"
    NUMBER = "number"
    TEXT = "text"
    YEARS = "years"


class DataItem:
    """
    Represents a single piece of data for the report, including its value and how it should be displayed.
    """
    def __init__(self, label: str, value, data_type: str):
        """
        Args:
            label (str): Name of the metric (e.g., "Purchase Price")
            value (any): Numeric or text value
            data_type (str): How it should be formatted in Excel
                             Options: "currency", "percent", "number", "text", "years"
        """
        self.label = label
        self.value = value
        self.data_type = data_type
