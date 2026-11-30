"""validation.py - Input handling and validation (Owner: Naman).

Two kinds of functions live here:
  * validate_*  : pure checks that return error messages (easy to unit test)
  * ask_*       : console helpers that keep asking until the input is valid
"""
from datetime import datetime

DATE_FORMAT = "%d-%m-%Y"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def validate_required(value):
    """Required percentage must be a number between 1 and 100."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return "Required percentage must be a number."
    if value < 1 or value > 100:
        return "Required percentage must be between 1 and 100."
    return None


def validate_input(name, attended, held, remaining, existing_names=()):
    """Check one subject's data. Returns a list of error strings (empty = valid)."""
    errors = []
    if not isinstance(name, str) or not name.strip():
        errors.append("Subject name cannot be empty.")
    elif name.strip().lower() in [n.lower() for n in existing_names]:
        errors.append(f"Subject '{name}' already exists.")
    for label, val in (("attended", attended), ("held", held), ("remaining", remaining)):
        if not isinstance(val, int) or isinstance(val, bool):
            errors.append(f"Classes {label} must be a whole number.")
        elif val < 0:
            errors.append(f"Classes {label} cannot be negative.")
    if not errors and attended > held:
        errors.append("Classes attended cannot exceed classes held.")
    return errors


def validate_timetable(timetable, subject_names):
    """Weekday names must be valid and every subject must be a known subject."""
    errors = []
    known = {n.lower() for n in subject_names}
    for day, subjects in timetable.items():
        if day not in WEEKDAYS:
            errors.append(f"'{day}' is not a valid weekday.")
        for s in subjects:
            if s.lower() not in known:
                errors.append(f"Timetable subject '{s}' on {day} is not in the subject list.")
    return errors


def parse_date(text):
    """Convert 'dd-mm-yyyy' to a date. Raises ValueError for bad input."""
    return datetime.strptime(text.strip(), DATE_FORMAT).date()


def validate_date_range(start, end):
    if end < start:
        return "Leave end date cannot be earlier than the start date."
    return None


# ---------- console helpers ----------
def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  Input cannot be empty.")


def ask_int(prompt, minimum=0, maximum=None):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if value < minimum or (maximum is not None and value > maximum):
            top = f" and {maximum}" if maximum is not None else " or more"
            print(f"  Please enter a number between {minimum}{top}." if maximum is not None
                  else f"  Please enter {minimum} or more.")
            continue
        return value


def ask_float(prompt, minimum=1, maximum=100):
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print("  Please enter a number.")
            continue
        error = validate_required(value) if (minimum, maximum) == (1, 100) else None
        if error:
            print(" ", error)
            continue
        return value


def ask_date(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            return parse_date(raw)
        except ValueError:
            print("  Use the format dd-mm-yyyy, for example 05-12-2026.")
