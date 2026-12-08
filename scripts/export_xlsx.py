"""Export reviewable source rows and computed totals to a plain Excel workbook."""

import argparse
from decimal import Decimal

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from scripts.method import METHOD
from scripts.output_common import add_output_arguments, load_bundle, summary_rows
from scripts.schema import COLUMNS


NUMERIC_FIELDS = {"capacity_mw", "investment_amount", "value_amount", "lat", "lon"}


def numeric_value(value):
    """Keep whole numbers as integers and fractional values as Excel numbers."""
    number = Decimal(value)
    if number == number.to_integral_value():
        return int(number)
    return float(number)


def set_text(cell, value):
    """Prevent source text beginning with '=' from becoming an Excel formula."""
    cell.value = str(value)
    cell.data_type = "s"


def style_sheet(sheet, widths):
    """Keep headers visible and rows filterable without hiding long evidence."""
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="252A32")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def field_width(field):
    """Reserve reading space for quoted text, scope notes and source links."""
    if field in {"quote", "summary", "notes", "investment_scope", "capacity_phase_note"}:
        return 65
    if field == "source_url":
        return 48
    if field in {"name", "owners_backers", "acquirer_investor", "target_counterparty"}:
        return 34
    return max(16, min(len(field) + 3, 28))


def write_record_sheet(workbook, table, rows):
    """Reuse schema columns and display units/precision beside numeric values."""
    sheet = workbook.create_sheet(table.title())
    fields = COLUMNS[table]
    sheet.append(fields)
    for row_number, row in enumerate(rows, 2):
        for column, field in enumerate(fields, 1):
            value = row[field]
            cell = sheet.cell(row_number, column)
            if not value:
                continue
            if field in NUMERIC_FIELDS:
                cell.value = numeric_value(value)
                cell.number_format = "#,##0.############"
                if field == "capacity_mw":
                    cell.number_format += ' "MW · ' + row["capacity_mw_type"] + '"'
                if field in {"lat", "lon"}:
                    cell.number_format += ' "· ' + row["geo_precision"] + ' precision"'
                if field in {"investment_amount", "value_amount"}:
                    currency_field = field.replace("amount", "currency")
                    cell.number_format += ' "' + row[currency_field] + '"'
            else:
                set_text(cell, value)
            if field == "source_url":
                cell.hyperlink = value
                cell.style = "Hyperlink"
    style_sheet(sheet, [field_width(field) for field in fields])


def write_workbook(tables, summary, path):
    """Create the five required sheets without macros or computed Excel formulas."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Summary"
    sheet.append(["Measure", "Value", "Meaning"])
    for values in summary_rows(summary):
        sheet.append(values)
        if values[0].startswith("Reported MW / "):
            sheet.cell(sheet.max_row, 2).value = numeric_value(values[1])
            kind = values[0].split(" / ")[1]
            sheet.cell(sheet.max_row, 2).number_format = '#,##0.############ "MW · ' + kind + '"'
    style_sheet(sheet, [48, 52, 90])
    for table in ("projects", "deals", "evidence"):
        write_record_sheet(workbook, table, tables[table])
    method = workbook.create_sheet("Method")
    method.append(["Topic", "Method"])
    for topic, text in METHOD:
        method.append([topic, text])
    style_sheet(method, [30, 115])
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.xlsx")
    workbook.save(temporary)
    temporary.replace(path)


def main():
    """Export only when the CSV inputs still match summary.json."""
    parser = argparse.ArgumentParser(description=__doc__)
    add_output_arguments(parser)
    args = parser.parse_args()
    tables, summary = load_bundle(args.data_dir, args.out_dir / "summary.json")
    path = args.out_dir / "Canada_Data_Centre_Tracker.xlsx"
    write_workbook(tables, summary, path)
    print(f"Wrote {path}.")


if __name__ == "__main__":
    main()
