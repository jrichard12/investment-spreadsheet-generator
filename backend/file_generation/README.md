# Investment Property Excel Report Generator

Professional Excel spreadsheet generator for real estate investment analysis. Creates clean, modern reports with comprehensive investment metrics for potential real estate clients.

## Features

- **4 Comprehensive Sections:**
  1. Investment Overview (property & mortgage details)
  2. Annual Expenses (all operating costs)
  3. Rental Potential (unit-by-unit breakdown)
  4. Financial Performance (cash flow analysis)

- **Professional Formatting:**
  - Modern color scheme (deep blue, emerald green accents)
  - Clean typography with proper hierarchy
  - Responsive column widths
  - Alternating row colors for readability
  - Conditional highlighting for positive/negative values

- **Realtor Branding:**
  - Dedicated space for realtor photo (120x120px)
  - Contact information section (name, company, phone, email)
  - Professional header layout

## Installation

Install required dependencies:

```bash
pip install -r backend/file_generation/requirements.txt
```

Or manually:

```bash
pip install openpyxl==3.1.2 Pillow==10.1.0
```

## Usage

### Basic Usage

Run the complete analysis from the workspace root:

```bash
python -m backend.scripts.main
```

This will:
1. Calculate all investment metrics
2. Generate `investment_report.xlsx` in the workspace root
3. Display results in the console

### Customizing Input Data

Edit `backend/scripts/main.py` and modify the `INVESTMENT_INPUTS` dictionary:

```python
INVESTMENT_INPUTS = {
    "purchase_price": 300000,
    "down_payment": 0.20,
    "interest_rate": 0.035,
    "amortization_period": 30,
    "expenses": {
        "property_tax": 0.012,  # Can be percentage or dollar amount
        "gas": 1500,
        "hydro": 1500,
        "insurance": 1200,
    },
    "rental_potential": {
        "units": {
            "unit_1": {
                "monthly_rent": 1500,
                "vacancy_rate": 0.05,
                "months_occupied": 12
            },
            # Add more units as needed
        }
    }
}
```

### Adding Realtor Information

In `backend/scripts/main.py`, update the `realtor_info` dictionary:

```python
realtor_info = {
    'name': 'Jane Smith',
    'company': 'Premier Real Estate',
    'phone': '(555) 123-4567',
    'email': 'jane.smith@example.com',
    'photo_path': 'path/to/headshot.jpg'  # Optional: 120x120px recommended
}
```

### Programmatic Usage

You can also call the generator directly from your own code:

```python
from backend.file_generation.excel_generator import generate_investment_report

inputs = { ... }  # Your input data
results = { ... }  # Your calculated results

report_path = generate_investment_report(
    inputs=inputs,
    results=results,
    output_path="custom_report.xlsx",
    realtor_info={
        'name': 'Your Name',
        'company': 'Your Company',
        'phone': '(555) 123-4567',
        'email': 'you@example.com'
    }
)
```

## Customization

### Changing Colors

Edit `backend/file_generation/excel_styles.py` in the `Colors` class:

```python
class Colors:
    PRIMARY = "1F4788"      # Deep blue - main accent
    SECONDARY = "4A90E2"    # Light blue
    ACCENT = "50C878"       # Emerald green - positive values
    WARNING = "E74C3C"      # Red - negative values
    # ... modify as needed
```

### Adjusting Layout

The generator uses a 4-column layout. To modify:

1. **Column Widths:** Edit `set_column_widths()` call in `InvestmentReportGenerator.__init__()`
2. **Section Spacing:** Adjust `self.current_row += N` in section methods
3. **Row Heights:** Modify `ws.row_dimensions[row].height` values

### Adding New Sections

To add a new section:

1. Create a new method in `InvestmentReportGenerator`:
   ```python
   def _add_my_custom_section(self, data):
       merge_and_format_title(
           self.ws, self.current_row, 1, 4,
           "5. MY CUSTOM SECTION"
       )
       self.current_row += 1
       # Add your content...
   ```

2. Call it in `generate_report()`:
   ```python
   def generate_report(self, inputs, results, output_path, realtor_info=None):
       self._add_header_section(realtor_info)
       self._add_investment_section(inputs, results)
       # ... other sections
       self._add_my_custom_section(data)  # Add here
       self._add_footer()
   ```

### Formatting New Data Types

The `excel_styles.py` module provides helper functions:

- `format_currency_cell(cell, value)` - Formats as `$1,234.56`
- `format_percentage_cell(cell, value)` - Formats as `3.50%`
- `format_number_cell(cell, value, decimals=2)` - Formats as `1,234.56`
- `add_value_highlight(cell, value)` - Adds green/red coloring

## File Structure

```
backend/
├── file_generation/
│   ├── __init__.py
│   ├── excel_generator.py      # Main report generator
│   ├── excel_styles.py         # Formatting utilities
│   └── requirements.txt        # Dependencies
├── calculation_engine/
│   └── calculations.py         # Financial calculations
└── scripts/
    └── main.py                 # Entry point
```

## Output Example

The generated Excel file includes:

- **Header:** Report title with date and realtor branding
- **Section 1:** Purchase price, down payment, loan details, monthly payment
- **Section 2:** Itemized annual expenses with totals
- **Section 3:** Unit-by-unit rental income breakdown
- **Section 4:** Cash flow analysis with color-coded results
- **Footer:** Professional disclaimer

## Tips

1. **Photo Requirements:** For best results, use square images (120x120px or larger)
2. **Expense Flexibility:** You can add/remove expense categories in `INVESTMENT_INPUTS`
3. **Multiple Units:** Add as many rental units as needed in `rental_potential.units`
4. **Batch Reports:** Loop through multiple properties and generate separate reports
5. **Excel Compatibility:** Output files work with Excel 2010+ and Google Sheets

## Troubleshooting

**Import errors:** Ensure you're running from workspace root with `-m backend.scripts.main`

**Missing dependencies:** Run `pip install -r backend/file_generation/requirements.txt`

**Photo not displaying:** Check file path is absolute and image format is supported (JPG/PNG)

**Formatting issues:** Verify openpyxl version is 3.1.2 or compatible

## Future Enhancements

Potential additions for future versions:

- [ ] Multi-year projection charts
- [ ] ROI and cap rate calculations
- [ ] Comparison tables for multiple properties
- [ ] PDF export option
- [ ] Interactive web dashboard
- [ ] Email distribution integration

## License

Internal use for investment analysis and client presentations.
