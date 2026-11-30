"""planner.py - Planning algorithms (Owner: Krishna).

safe_to_miss(), classes_needed(), project_semester(), compare_lab_theory()
"""
from core import meets, calculate_attendance

MAX_SEARCH = 100000  


def safe_to_miss(attended, held, required, remaining=None):
    """Largest y such that attended / (held + y) >= required%. (Loop version.)

    If `remaining` is given, y can never exceed the classes still left.
    """
    if held == 0:
        return 0
    y = 0
    while meets(attended, held + y + 1, required):
        if remaining is not None and y + 1 > remaining:
            break
        y += 1
        if y > MAX_SEARCH:
            break
    return y


def classes_needed(attended, held, required, remaining=None):
    """Smallest x such that (attended + x) / (held + x) >= required%.

    Returns None when recovery is impossible (not enough classes remaining,
    or the target can never be reached, e.g. 100% after missing a class).
    """
    if held == 0 or meets(attended, held, required):
        return 0
    x = 0
    while not meets(attended + x, held + x, required):
        x += 1
        if (remaining is not None and x > remaining) or x > MAX_SEARCH:
            return None
    return x


def project_semester(attended, held, remaining):
    """Best / worst / current-rate final attendance if `remaining` classes are still to come."""
    total = held + remaining
    if total == 0:
        return None
    current = calculate_attendance(attended, held)
    expected_attended = (current / 100 * remaining) if current is not None else 0
    return {
        "best": (attended + remaining) / total * 100,
        "worst": attended / total * 100,
        "current_rate": (attended + expected_attended) / total * 100,
        "expected_attended": expected_attended,
    }


def compare_lab_theory(subject_a, subject_b):
    """Percentage drop caused by missing ONE class in each of two subjects."""
    out = []
    for s in (subject_a, subject_b):
        before = calculate_attendance(s["attended"], s["held"])
        after = calculate_attendance(s["attended"], s["held"] + 1)
        drop = (before - after) if before is not None else None
        out.append({"name": s["name"], "type": s.get("type", ""), "before": before,
                    "after": after, "drop": drop})
    return out
