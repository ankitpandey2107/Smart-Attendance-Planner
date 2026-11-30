"""core.py - Basic calculations (Owner: Ankit).

calculate_attendance(), get_status(), leave_impact()
"""
from datetime import timedelta

SAFE, WARNING, DANGER, NO_DATA = "Safe", "Warning", "Danger", "No data"
SAFE_BUFFER = 5  # percentage points above the requirement that count as 'Safe'


def meets(attended, held, required):
    """True if attended/held >= required%. Integer-style comparison avoids float surprises."""
    return attended * 100 >= required * held - 1e-9


def calculate_attendance(attended, held):
    """Attendance % = attended / held * 100. Returns None if no classes held (no divide by zero)."""
    if held == 0:
        return None
    return attended / held * 100


def get_status(percentage, required):
    """Safe: >= R+5, Warning: R <= % < R+5, Danger: % < R."""
    if percentage is None:
        return NO_DATA
    if percentage >= required + SAFE_BUFFER:
        return SAFE
    if percentage >= required - 1e-9:
        return WARNING
    return DANGER


def count_classes(subjects, timetable, start, end):
    """Count scheduled classes per subject between start and end (inclusive).

    Each date is converted to a weekday name and the subjects listed for that
    weekday in the timetable are counted. Days with no entry (Saturday, Sunday) give 0.
    """
    counts = {s["name"]: 0 for s in subjects}
    day = start
    while day <= end:
        for subject_name in timetable.get(day.strftime("%A"), []):
            for real_name in counts:                       # case-insensitive match
                if real_name.lower() == subject_name.lower():
                    counts[real_name] += 1
        day += timedelta(days=1)
    return counts


def leave_impact(subjects, timetable, start, end, required):
    """Effect of a planned leave (start..end inclusive) on every subject.

    Every class scheduled on those weekdays counts as one missed class.
    Returns (list of result dicts, total_days).
    """
    missed = count_classes(subjects, timetable, start, end)
    total_days = (end - start).days + 1

    results = []
    for s in subjects:
        m = missed[s["name"]]
        before = calculate_attendance(s["attended"], s["held"])
        after = calculate_attendance(s["attended"], s["held"] + m)
        results.append({
            "name": s["name"], "missed": m,
            "before": before, "before_status": get_status(before, required),
            "after": after, "after_status": get_status(after, required),
        })
    return results, total_days
