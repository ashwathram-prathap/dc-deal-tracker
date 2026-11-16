"""Share simple CSV and date helpers without hiding the data model."""

import calendar
import csv
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from scripts.schema import COLUMNS


def read_csv(path, table):
    """Read strings without changing numeric precision or empty cells."""
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        if reader.fieldnames != COLUMNS[table]:
            raise ValueError(f"headers must be exactly {','.join(COLUMNS[table])}")
        rows = []
        for row_number, row in enumerate(reader, start=2):
            if None in row or None in row.values():
                raise ValueError(f"row {row_number} has the wrong number of cells")
            rows.append(row)
    return rows


def write_csv(path, table, rows):
    """Write schema order and replace only after a full file is ready."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS[table])
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def split_values(value):
    """Split a semicolon list; a blank cell contains no values."""
    if not value:
        return []
    return value.split(";")


def parse_number(value):
    """Parse a finite decimal without rounding a reported value."""
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError("must be a number") from None
    if not number.is_finite():
        raise ValueError("must be a finite number")
    return number


def date_bounds(value, full_date=False):
    """Represent partial dates as a range rather than inventing a day."""
    pattern = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
    if not full_date:
        pattern = r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?"
    if re.fullmatch(pattern, value) is None:
        raise ValueError("must be an ISO date with the allowed precision")
    parts = [int(part) for part in value.split("-")]
    if len(parts) == 1:
        return date(parts[0], 1, 1), date(parts[0], 12, 31)
    if len(parts) == 2:
        last_day = calendar.monthrange(parts[0], parts[1])[1]
        return date(parts[0], parts[1], 1), date(parts[0], parts[1], last_day)
    parsed = date(*parts)
    return parsed, parsed
