import math
from decimal import Decimal
from typing import Any
from pydantic import ValidationError
from app.schemas.imports import EmployeeImport

REQUIRED_COLUMNS = ("name", "email", "department", "salary")

def human_readable_errors(errors: list[dict[str, Any]]) -> list[str]:
    """Translate schema errors into messages suitable for an import report."""
    messages: list[str] = []
    for error in errors:
        field = str(error["loc"][-1]).replace("_", " ").capitalize()
        error_type = error["type"]
        if error_type.startswith("value_error") and field == "Email":
            messages.append("Email address is invalid.")
        elif error_type in {"decimal_parsing", "decimal_type", "decimal_max_digits", "decimal_max_places", "greater_than"} and field == "Salary":
            messages.append("Salary must be a positive number with no more than two decimal places.")
        elif error_type == "string_too_long":
            messages.append(f"{field} is too long.")
        else:
            messages.append(f"{field} is invalid.")
    return messages
def normalize(value: Any) -> Any:
    if value is None or (isinstance(value, float) and math.isnan(value)): return None
    return str(value).strip() if isinstance(value, str) else value
def validate_rows(rows: list[dict[str, Any]], existing_emails: set[str]) -> tuple[list[dict], list[dict]]:
    valid, invalid, seen = [], [], set()
    for index, raw in enumerate(rows, start=2):
        data = {key: normalize(raw.get(key)) for key in REQUIRED_COLUMNS}
        original = {str(k): normalize(v) for k, v in raw.items()}
        missing = [key for key, value in data.items() if value in (None, "")]
        reasons = []
        if missing: reasons.append("Empty required value(s): " + ", ".join(missing))
        email = str(data.get("email") or "").lower()
        # Add the email after evaluating this row so its first occurrence remains valid.
        if email and email in seen: reasons.append("Duplicate email found in uploaded file.")
        if email and email in existing_emails: reasons.append("Email already exists in database.")
        parsed = None
        if not missing:
            try:
                parsed = EmployeeImport(**{**data, "email": email})
            except ValidationError as exc:
                reasons.extend(human_readable_errors(exc.errors()))
        if reasons:
            invalid.append({"row_number": index, "reason": "; ".join(dict.fromkeys(reasons)), "data": original})
        elif parsed:
            record = parsed.model_dump()
            record["salary"] = Decimal(record["salary"])
            valid.append(record)
        if email: seen.add(email)
    return valid, invalid
