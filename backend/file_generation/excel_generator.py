"""
Investment Property Report Generator
Creates professional Excel spreadsheets for real estate investment analysis.
"""

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Font, Alignment, PatternFill
import os
from datetime import datetime
import logging

# Configure logging for debugging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter('%(levelname)s - %(name)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

from file_generation.excel_styles import (
    Colors, Fonts, Fills, Borders, Alignments,
    format_header_row, format_data_row, format_currency_cell,
    format_percentage_cell, format_number_cell, merge_and_format_title,
    set_column_widths, add_value_highlight
)


class InvestmentReportGenerator:
    """
    Generates a clean, landscape-oriented investment analysis spreadsheet
    optimized for executive readability.
    """

    def __init__(self):
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = "Investment Analysis"
        self.current_row = 1

        # Landscape setup
        self.ws.page_setup.orientation = self.ws.ORIENTATION_LANDSCAPE
        self.ws.page_setup.fitToWidth = 1
        self.ws.page_setup.fitToHeight = 1

        # Fixed 8-column grid with spacers to fill landscape width
        set_column_widths(self.ws, {
            1: 26, 2: 13,
            3: 3,  # spacer (narrow)
            4: 28, 5: 18,
            6: 3,  # spacer (narrow)
            7: 28, 8: 13
        })

    def generate_report(self, report, output_path):
        self._add_title()
        self._add_executive_summary(report.returns)
        self._add_main_grid(report)
        self._add_realtor_section(report.realtor_info)
        self._add_footer()

        self.wb.save(output_path)
        return output_path

    # ─────────────────────────────────────────────
    # HEADER + EXECUTIVE SUMMARY
    # ─────────────────────────────────────────────

    def _add_title(self):
        merge_and_format_title(
            self.ws, self.current_row, 1, 8,
            "INVESTMENT PROPERTY ANALYSIS",
            font=Fonts.TITLE,
            fill=Fills.SECTION
        )
        self.ws.row_dimensions[self.current_row].height = 36
        self.current_row += 1

    def _add_executive_summary(self, returns):
        merge_and_format_title(
            self.ws, self.current_row, 1, 8,
            "EXECUTIVE SUMMARY",
            font=Fonts.HEADER_DARK,
            fill=Fills.WHITE
        )
        self.current_row += 1

        # Pull all items directly from Returns, which references Investment/Expenses/Mortgage
        summary_items = returns.get_executive_summary_items()

        for i, item in enumerate(summary_items):
            # three data columns across (1-2), (4-5), (7-8) with spacer col between
            col = 1 + (i % 3) * 3
            row = self.current_row + (i // 3)

            label_cell = self.ws.cell(row=row, column=col)
            label_cell.value = item.label
            label_cell.font = Fonts.BOLD
            label_cell.alignment = Alignments.LEFT

            value_cell = self.ws.cell(row=row, column=col + 1)
            format_currency_cell(value_cell, item.value)
            
            # Expenses are always bad (red), rental income always good (green), cash flow is dynamic
            is_expense = "Expense" in item.label
            is_upfront = "Upfront" in item.label  # treat upfront costs as expenses (red)
            is_cash_flow = "Cash Flow" in item.label
            is_income = "Income" in item.label
            
            if is_cash_flow:
                # Dynamic coloring: negative cash flow = red, positive = green
                add_value_highlight(value_cell, item.value, positive_is_good=True)
            elif is_expense or is_upfront:
                # Expenses always red
                add_value_highlight(value_cell, item.value, positive_is_good=False)
            elif is_income:
                # Income always green
                add_value_highlight(value_cell, item.value, positive_is_good=True)

        # Advance rows: ensure enough space below summary block
        self.current_row += max(3, (len(summary_items) + 2) // 3)

    # ─────────────────────────────────────────────
    # MAIN GRID (SIDE BY SIDE)
    # ─────────────────────────────────────────────

    def _add_main_grid(self, report):
        start_row = self.current_row

        # Top row: Investment | Mortgage | Expenses
        self._block_investment(report.investment, start_row, 1)
        self._block_mortgage(report.mortgage, start_row, 4)
        # Include mortgage annual payment as first expense row for visual grouping
        self._block_expenses(report.expenses, start_row, 7, annual_mortgage=report.mortgage.annual_payment)

        # Compute vertical advance: title row + max item count across the three blocks
        top_heights = [
            1 + len(report.investment.get_data_items()),
            1 + len(report.mortgage.get_data_items()),
            # Add one to expenses height if we display annual mortgage in that block
            1 + len(report.expenses.get_data_items()) + (1 if getattr(report.mortgage, 'annual_payment', 0) else 0)
        ]
        self.current_row = start_row + max(top_heights) + 1  # spacer row before next tier

        # Second row: Rental Income | Returns
        self._block_rental(report.rental_income, self.current_row, 1)
        self._block_returns(report.returns, self.current_row, 4)

        self.current_row += 4

    def _block_title(self, title, row, col_start, col_end):
        merge_and_format_title(
            self.ws, row, col_start, col_end,
            title,
            font=Fonts.HEADER,
            fill=Fills.SECTION
        )

    def _block_investment(self, investment, row, col):
        self._block_title("INVESTMENT", row, col, col + 1)
        data_items = investment.get_data_items()
        data = [(item.label, item.value, self._map_data_type(item.data_type)) for item in data_items]
        self._vertical_kv(data, row + 1, col)

    def _block_expenses(self, expenses, row, col, annual_mortgage=None):
        self._block_title("EXPENSES", row, col, col + 1)
        data_items = expenses.get_data_items()
        
        # Separate regular expenses from total
        regular_items = [item for item in data_items if item.label != "TOTAL"]
        total_item = next((item for item in data_items if item.label == "TOTAL"), None)
        
        # Build display rows, optionally prepending Annual Mortgage from mortgage object
        rows = []
        if annual_mortgage is not None:
            try:
                if float(annual_mortgage) != 0:
                    rows.append(("Annual Mortgage", float(annual_mortgage), 'currency'))
            except Exception:
                pass
        rows.extend([(item.label, item.value, self._map_data_type(item.data_type)) for item in regular_items])
        
        # Add expense rows
        self._vertical_kv(rows, row + 1, col, negative=True)
        
        # Add TOTAL row with top border and bold styling
        if total_item:
            total_row = row + 1 + len(rows)
            label_cell = self.ws.cell(row=total_row, column=col)
            label_cell.value = total_item.label
            label_cell.font = Fonts.BOLD
            label_cell.border = Borders.TOP_THIN

            # Compute displayed total = expenses total + annual mortgage (if provided)
            displayed_total = total_item.value
            try:
                if annual_mortgage is not None:
                    displayed_total = float(displayed_total) + float(annual_mortgage or 0)
            except Exception:
                pass

            value_cell = self.ws.cell(row=total_row, column=col + 1)
            format_currency_cell(value_cell, displayed_total)
            value_cell.font = Font(bold=True, color=Colors.WARNING)
            value_cell.border = Borders.TOP_THIN

    def _block_returns(self, returns, row, col):
        self._block_title("RETURNS", row, col, col + 1)
        data_items = returns.get_data_items()
        data = [(item.label, item.value, self._map_data_type(item.data_type)) for item in data_items]
        self._vertical_kv(data, row + 1, col, highlight=True)

    def _block_rental(self, rental_income, row, col):
        # Title spans only data columns (exclude spacer col 3)
        self._block_title("RENTAL INCOME", row, col, col + 1)
        data_items = rental_income.get_data_items()
        data = [(item.label, item.value, self._map_data_type(item.data_type)) for item in data_items]
        self._vertical_kv(data, row + 1, col)

    def _block_mortgage(self, mortgage, row, col):
        # Title spans only data columns (exclude spacer col 6)
        self._block_title("MORTGAGE", row, col, col + 1)
        data_items = mortgage.get_data_items()
        data = [(item.label, item.value, self._map_data_type(item.data_type)) for item in data_items]
        self._vertical_kv(data, row + 1, col)

    # ─────────────────────────────────────────────
    # HELPERS
    # ─────────────────────────────────────────────

    def _map_data_type(self, data_type):
        """Map DataType enum to formatting string"""
        from domain.data_item import DataType
        
        if data_type == DataType.CURRENCY:
            return 'currency'
        elif data_type == DataType.PERCENT:
            return 'percentage'
        elif data_type == DataType.NUMBER or data_type == DataType.YEARS:
            return 'number'
        elif data_type == DataType.TEXT:
            return 'text'
        else:
            return 'currency'  # default

    def _vertical_kv(self, items, row, col, negative=False, highlight=False):
        for item in items:
            if isinstance(item, tuple) and len(item) == 3:
                # Format: (label, value, data_type)
                label, value, data_type = item
            elif isinstance(item, tuple) and len(item) == 2:
                # Format: (label, value) - default to currency
                label, value = item
                data_type = 'currency'
            else:
                continue
                
            self.ws.cell(row=row, column=col).value = label
            cell = self.ws.cell(row=row, column=col + 1)
            
            # Apply formatting based on data type
            if data_type == 'percentage':
                format_percentage_cell(cell, value)
            elif data_type == 'number':
                format_number_cell(cell, value, decimals=0)
            else:  # 'currency' or default
                format_currency_cell(cell, value)

            if highlight:
                add_value_highlight(cell, value)
            elif negative:
                cell.font = Font(bold=True, color=Colors.WARNING)

            row += 1

    def _add_realtor_section(self, realtor_info):
        """Add branded realtor section with left logo, centered right-aligned info, and right photo"""
        if not realtor_info:
            return

        # Spacer before section
        self.current_row += 2
        section_start = self.current_row

        # Column layout: [1-2]: left logo | [4-7]: contact info (right-aligned) | [7-8]: realtor photo

        # Left logo (Initia square) — merge A:B cells and center image
        # Merge cells A:B for the logo area (3 rows)
        self.ws.merge_cells(start_row=section_start, start_column=1, end_row=section_start + 2, end_column=2)
        
        # Format merged cell
        logo_cell = self.ws.cell(row=section_start, column=1)
        logo_cell.fill = PatternFill(start_color=Colors.WHITE, end_color=Colors.WHITE, fill_type='solid')
        logo_cell.border = Borders.NONE
        logo_cell.alignment = Alignment(horizontal='center', vertical='center')
        
        logo_path_candidates = [
            os.path.join(os.path.dirname(__file__), 'images', 'initia_square.png'),
            os.path.join(os.path.dirname(__file__), 'images', 'initia_square.jpg'),
        ]
        logger.debug(f"[LOGO] __file__ = {__file__}")
        logger.debug(f"[LOGO] __file__ dirname = {os.path.dirname(__file__)}")
        logger.debug(f"[LOGO] Candidate paths: {logo_path_candidates}")
        
        logo_path = next((p for p in logo_path_candidates if os.path.exists(p)), None)
        logger.debug(f"[LOGO] Found logo at: {logo_path}")
        
        if logo_path:
            try:
                logger.debug(f"[LOGO] Attempting to load image from: {logo_path}")
                logo = XLImage(logo_path)
                logger.debug(f"[LOGO] Successfully loaded image. Size: {getattr(logo, 'width', 'unknown')}x{getattr(logo, 'height', 'unknown')}")
                # Target visual box ~240x140px for logo (more rectangular and longer)
                target_w, target_h = 240, 140
                iw, ih = getattr(logo, 'width', target_w), getattr(logo, 'height', target_h)
                if iw and ih:
                    aspect = iw / ih
                    # Fit within target box, preserving aspect
                    if aspect >= 1:
                        logo.width = target_w
                        logo.height = int(target_w / aspect)
                    else:
                        logo.height = target_h
                        logo.width = int(target_h * aspect)
                logger.debug(f"[LOGO] Scaled to: {logo.width}x{logo.height}")
                self.ws.add_image(logo, f'A{section_start}')
                logger.debug(f"[LOGO] Successfully added image to worksheet")
            except Exception as e:
                logger.error(f"[LOGO] Failed to load/add logo image: {type(e).__name__}: {e}", exc_info=True)
        else:
            logger.warning(f"[LOGO] No logo image found in candidates: {logo_path_candidates}")

        # Realtor photo on right — merge G:H cells and center image
        # Merge cells G:H for the image area (3 rows)
        self.ws.merge_cells(start_row=section_start, start_column=7, end_row=section_start + 2, end_column=8)
        
        # Format merged cell
        merged_cell = self.ws.cell(row=section_start, column=7)
        merged_cell.fill = PatternFill(start_color=Colors.WHITE, end_color=Colors.WHITE, fill_type='solid')
        merged_cell.border = Borders.NONE
        merged_cell.alignment = Alignment(horizontal='center', vertical='center')
        
        photo_path = realtor_info.get('photo_path') if realtor_info else None
        if not photo_path:
            # Fallback to default image in images folder
            default_photo = os.path.join(os.path.dirname(__file__), 'images', 'realtor.jpg')
            logger.debug(f"[PHOTO] No photo_path provided. Checking default: {default_photo}")
            photo_path = default_photo if os.path.exists(default_photo) else None
        
        logger.debug(f"[PHOTO] Resolved photo_path: {photo_path}")
        
        if photo_path and os.path.exists(photo_path):
            try:
                logger.debug(f"[PHOTO] Attempting to load image from: {photo_path}")
                headshot = XLImage(photo_path)
                logger.debug(f"[PHOTO] Successfully loaded image. Size: {getattr(headshot, 'width', 'unknown')}x{getattr(headshot, 'height', 'unknown')}")
                # Target visual box ~220x220px for headshot (slightly bigger than info rows)
                target_w, target_h = 220, 220
                iw, ih = getattr(headshot, 'width', target_w), getattr(headshot, 'height', target_h)
                if iw and ih:
                    aspect = iw / ih
                    if aspect >= 1:
                        headshot.width = target_w
                        headshot.height = int(target_w / aspect)
                    else:
                        headshot.height = target_h
                        headshot.width = int(target_h * aspect)
                logger.debug(f"[PHOTO] Scaled to: {headshot.width}x{headshot.height}")
                # Anchor to column G to keep image centered within merged G:H
                self.ws.add_image(headshot, f'G{section_start}')
                logger.debug(f"[PHOTO] Successfully added image to worksheet")
            except Exception as e:
                logger.error(f"[PHOTO] Failed to load/add photo image: {type(e).__name__}: {e}", exc_info=True)
        else:
            logger.warning(f"[PHOTO] No photo image found. Path exists: {photo_path and os.path.exists(photo_path)}, photo_path: {photo_path}")

        # Contact Info in center columns (3-6), right-aligned
        info_row = section_start
        # Name
        if realtor_info and realtor_info.get('name'):
            name_cell = self.ws.cell(row=info_row, column=3)
            name_cell.value = realtor_info['name']
            name_cell.font = Font(name="Calibri", size=14, bold=True, color=Colors.PRIMARY)
            name_cell.alignment = Alignment(horizontal='right', vertical='center')
            self.ws.merge_cells(start_row=info_row, start_column=3, end_row=info_row, end_column=6)
            info_row += 1
        # Company
        if realtor_info and realtor_info.get('company'):
            company_cell = self.ws.cell(row=info_row, column=3)
            company_cell.value = realtor_info['company']
            company_cell.font = Font(name="Calibri", size=11, color=Colors.SECONDARY, italic=True)
            company_cell.alignment = Alignment(horizontal='right', vertical='center')
            self.ws.merge_cells(start_row=info_row, start_column=3, end_row=info_row, end_column=6)
            info_row += 1
        # Contact lines (phone | email), right-aligned
        contact_text = []
        if realtor_info and realtor_info.get('phone'):
            contact_text.append(f"{realtor_info['phone']}")
        if realtor_info and realtor_info.get('email'):
            contact_text.append(f"{realtor_info['email']}")
        if contact_text:
            contact_cell = self.ws.cell(row=info_row, column=3)
            contact_cell.value = "  |  ".join(contact_text)
            contact_cell.font = Fonts.NORMAL
            contact_cell.alignment = Alignment(horizontal='right', vertical='center')
            self.ws.merge_cells(start_row=info_row, start_column=3, end_row=info_row, end_column=6)

        # Adjust column widths and row heights to allocate visual space
        # Columns A:B (logo), C:F (info), G:H (photo)
        try:
            from .excel_styles import set_column_widths
            # Make outer lanes (logo/photo) slimmer again; center info modest width
            set_column_widths(self.ws, {1: 20, 2: 13, 3: 3, 4: 24, 5: 22, 6: 3, 7: 19, 8: 13})
        except Exception:
            # Fallback if import path differs
            self.ws.column_dimensions['A'].width = 16
            self.ws.column_dimensions['B'].width = 16
            self.ws.column_dimensions['C'].width = 18
            self.ws.column_dimensions['D'].width = 18
            self.ws.column_dimensions['E'].width = 18
            self.ws.column_dimensions['F'].width = 18
            self.ws.column_dimensions['G'].width = 16
            self.ws.column_dimensions['H'].width = 16

        # Make contact info rows moderately tall for aesthetics and image fit
        # Three rows at height 36 each
        self.ws.row_dimensions[section_start].height = 36
        self.ws.row_dimensions[section_start + 1].height = 36
        self.ws.row_dimensions[section_start + 2].height = 36

        # Spacer after section: add one blank row so the disclaimer never overlaps or sits under images
        self.current_row = section_start + 4
    
    def _add_footer(self):
        """Add footer with disclaimer"""
        
        disclaimer_cell = self.ws.cell(row=self.current_row, column=1)
        disclaimer_cell.value = (
            "Disclaimer: This analysis is for informational purposes."
            "Please consult a financial advisor before making investment decisions."
        )
        disclaimer_cell.font = Fonts.SMALL
        disclaimer_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        
        # Merge across all columns
        self.ws.merge_cells(
            start_row=self.current_row, start_column=1,
            end_row=self.current_row, end_column=8
        )
        
        self.ws.row_dimensions[self.current_row].height = 15


def generate_investment_report(report, output_path="investment_report.xlsx"):
    """
    Convenience function to generate an investment report.
    
    Args:
        report (InvestmentReport): Complete investment report object
        output_path (str): Path to save Excel file
    
    Returns:
        str: Path to generated file
    """
    generator = InvestmentReportGenerator()
    return generator.generate_report(report, output_path)
