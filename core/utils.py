"""Small helpers shared by every module."""
import csv
import io
import json
from datetime import date
from decimal import Decimal, InvalidOperation

MAX_CSV_BYTES = 2 * 1024 * 1024


def parse_whole(text):
    try:
        value = int(text)
    except (TypeError, ValueError):
        return None
    return value if abs(value) < 10**12 else None


def parse_number(text):
    try:
        value = Decimal(text)
    except (TypeError, InvalidOperation):
        return None
    return value if value.is_finite() and abs(value) < 10**12 else None


def parse_day(text):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return None


def clean_cell(value):
    """Trim a CSV cell and undo the formula guard added on export."""
    text = (value or "").strip()
    if len(text) > 1 and text[0] == "'" and text[1] in "=+-@":
        return text[1:]
    return text


def status_value(model, text):
    """Accept either the stored status or its label; blank means the first status."""
    if not text:
        return model.Status.values[0]
    for value, label in model.Status.choices:
        if text.lower() in (value.lower(), str(label).lower()):
            return value
    return text


def read_csv(upload):
    """Return (rows, errors) for an uploaded CSV file."""
    if upload is None:
        return [], ["Choose a CSV file first."]
    if upload.size > MAX_CSV_BYTES:
        return [], ["The file is larger than 2 MB."]
    try:
        text = upload.read().decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(text)))
    except (UnicodeDecodeError, csv.Error):
        return [], ["The file is not a readable UTF-8 CSV file."]
    return rows, []


def read_json(request):
    """Return the request body as a dict, or None when it is not a JSON object."""
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None
