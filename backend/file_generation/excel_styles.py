"""
Excel styling and formatting utilities for investment report generation.
Provides consistent, professional formatting across the spreadsheet.
Aligned to the official palette: White, Yellow (#FED00A), Dark Grey (#4C4C4C), Light Grey (#8B8C90).
"""

from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Color Palette - official branding
class Colors:
    """Color scheme for the investment report"""
    PRIMARY = "FED00A"       # Brand yellow for accents/highlights
    SECONDARY = "4C4C4C"     # Dark grey for text and backgrounds
    ACCENT = "50C878"        # Green for positive values
    WARNING = "E74C3C"       # Red for negative values
    HEADER_BG = "4C4C4C"     # Dark header background
    SECTION_BG = "8B8C90"    # Light grey for section fills
    WHITE = "FFFFFF"
    LIGHT_BLUE = "FFF7CC"    # Soft yellow tint for alternate rows
    TEXT_DARK = "4C4C4C"     # Dark grey text
    LIGHT_GREY = "8B8C90"    # Explicit light grey reference

# Font Styles
class Fonts:
    """Standard font configurations"""
    TITLE = Font(name="Calibri", size=20, bold=True, color=Colors.WHITE)
    SECTION_HEADER = Font(name="Calibri", size=14, bold=True, color=Colors.PRIMARY)
    HEADER = Font(name="Calibri", size=11, bold=True, color=Colors.WHITE)  # For dark backgrounds
    HEADER_DARK = Font(name="Calibri", size=11, bold=True, color=Colors.TEXT_DARK)  # For light backgrounds
    NORMAL = Font(name="Calibri", size=11, color=Colors.TEXT_DARK)
    BOLD = Font(name="Calibri", size=11, bold=True, color=Colors.TEXT_DARK)
    SMALL = Font(name="Calibri", size=9, color=Colors.TEXT_DARK)

# Fill Patterns
class Fills:
    """Background fill patterns"""
    HEADER = PatternFill(start_color=Colors.HEADER_BG, end_color=Colors.HEADER_BG, fill_type="solid")
    SECTION = PatternFill(start_color=Colors.SECTION_BG, end_color=Colors.SECTION_BG, fill_type="solid")
    LIGHT_BLUE = PatternFill(start_color=Colors.LIGHT_BLUE, end_color=Colors.LIGHT_BLUE, fill_type="solid")
    ACCENT = PatternFill(start_color=Colors.PRIMARY, end_color=Colors.PRIMARY, fill_type="solid")
    WHITE = PatternFill(start_color=Colors.WHITE, end_color=Colors.WHITE, fill_type="solid")

# Borders
class Borders:
    """Border styles"""
    THIN = Border(
        left=Side(style='thin', color=Colors.TEXT_DARK),
        right=Side(style='thin', color=Colors.TEXT_DARK),
        top=Side(style='thin', color=Colors.TEXT_DARK),
        bottom=Side(style='thin', color=Colors.TEXT_DARK)
    )
    MEDIUM = Border(
        left=Side(style='medium', color=Colors.PRIMARY),
        right=Side(style='medium', color=Colors.PRIMARY),
        top=Side(style='medium', color=Colors.PRIMARY),
        bottom=Side(style='medium', color=Colors.PRIMARY)
    )
    BOTTOM_THICK = Border(
        bottom=Side(style='thick', color=Colors.PRIMARY)
    )
    TOP_THIN = Border(
        top=Side(style='thin', color=Colors.TEXT_DARK)
    )
    NONE = Border()

# Alignments
class Alignments:
    """Text alignment configurations"""
    CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)
    LEFT = Alignment(horizontal='left', vertical='center', wrap_text=False)
    RIGHT = Alignment(horizontal='right', vertical='center', wrap_text=False)
    CENTER_WRAP = Alignment(horizontal='center', vertical='center', wrap_text=True)

# Header formatting
def format_header_row(ws, row, start_col, end_col):
    for col in range(start_col, end_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = Fonts.HEADER
        cell.fill = Fills.SECTION
        cell.border = Borders.THIN
        cell.alignment = Alignments.CENTER

# Data row formatting with optional alternate row color
def format_data_row(ws, row, start_col, end_col, is_alt=False):
    for col in range(start_col, end_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = Fonts.NORMAL
        cell.border = Borders.THIN
        cell.fill = Fills.LIGHT_BLUE if is_alt else Fills.WHITE

# Currency formatting
def format_currency_cell(cell, value):
    cell.value = value
    cell.number_format = '$#,##0.00'
    cell.alignment = Alignments.RIGHT

# Percentage formatting
def format_percentage_cell(cell, value):
    cell.value = value
    cell.number_format = '0.00%'
    cell.alignment = Alignments.RIGHT

# Number formatting
def format_number_cell(cell, value, decimals=2):
    cell.value = value
    cell.number_format = f'#,##0.{"0"*decimals}' if decimals > 0 else '#,##0'
    cell.alignment = Alignments.RIGHT

# Merge cells and format as title
def merge_and_format_title(ws, row, start_col, end_col, title, font=None, fill=None):
    start_cell = ws.cell(row=row, column=start_col)
    ws.merge_cells(start_row=row, start_column=start_col, end_row=row, end_column=end_col)
    start_cell.value = title
    start_cell.font = font or Fonts.SECTION_HEADER
    start_cell.alignment = Alignments.CENTER
    if fill:
        start_cell.fill = fill
    start_cell.border = Borders.BOTTOM_THICK

# Set column widths
def set_column_widths(ws, widths):
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width

# Highlight positive/negative values
def add_value_highlight(cell, value, positive_is_good=True):
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return
    if numeric > 0:
        color = Colors.ACCENT if positive_is_good else Colors.WARNING
    elif numeric < 0:
        color = Colors.WARNING if positive_is_good else Colors.ACCENT
    else:
        return
    cell.font = Font(name="Calibri", size=11, bold=True, color=color)
