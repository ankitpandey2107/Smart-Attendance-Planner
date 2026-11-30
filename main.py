"""main.py - Smart Attendance Planner: menu loop and integration (Owner: Ankit).

Run:  python main.py
"""
import storage
from core import calculate_attendance, get_status, leave_impact
from planner import safe_to_miss, classes_needed, project_semester, compare_lab_theory
from validation import (validate_input, validate_required, validate_timetable, validate_date_range,
                        ask_text, ask_int, ask_float, ask_date, WEEKDAYS)

MENU = """
========== SMART ATTENDANCE PLANNER ==========
 1. View all subjects (status + priority)
 2. Add or update a subject
 3. Safe-to-miss calculator
 4. Recovery calculator
 5. End-of-semester projection
 6. Planned-leave impact
 7. Lab vs theory comparison
 8. Change required percentage
 9. Add a class to the weekly timetable
10. Generate report file
 0. Save and exit
"""


def fmt(pct):
    return "  --  " if pct is None else f"{pct:5.1f}%"


def pick_subject(subjects):
    """Let the user choose a subject by number. Returns the subject dict or None."""
    if not subjects:
        print("  No subjects yet. Add one first (option 2).")
        return None
    for i, s in enumerate(subjects, 1):
        print(f"  {i}. {s['name']}")
    return subjects[ask_int("Choose subject number: ", 1, len(subjects)) - 1]


def show_subjects(subjects, required):
    if not subjects:
        print("  No subjects yet.")
        return
    print(f"\nRequired attendance: {required:g}%   (lowest attendance first = needs attention first)")
    print(f"{'Subject':<20}{'Type':<8}{'Attended':>9}{'Held':>6}{'Left':>6}{'  Att %':>9}   Status")
    print("-" * 72)
    ranked = sorted(subjects, key=lambda s: calculate_attendance(s["attended"], s["held"]) or 0)
    for s in ranked:
        pct = calculate_attendance(s["attended"], s["held"])
        print(f"{s['name']:<20}{s['type']:<8}{s['attended']:>9}{s['held']:>6}{s['remaining']:>6}"
              f"{fmt(pct):>9}   {get_status(pct, required)}")


def add_or_update(subjects):
    name = ask_text("Subject name: ")
    existing = next((s for s in subjects if s["name"].lower() == name.lower()), None)
    kind = "Lab" if ask_text("Type (T = Theory, L = Lab): ").lower().startswith("l") else "Theory"
    while True:
        held = ask_int("Classes held so far: ")
        attended = ask_int("Classes attended so far: ")
        remaining = ask_int("Classes remaining in semester: ")
        errors = validate_input(name, attended, held, remaining,
                                [] if existing else [s["name"] for s in subjects])
        if not errors:
            break
        for e in errors:
            print("  ", e)
    record = {"name": name, "type": kind, "attended": attended, "held": held, "remaining": remaining}
    if existing:
        existing.update(record)
        print("  Subject updated.")
    else:
        subjects.append(record)
        print("  Subject added.")


def do_safe_to_miss(subjects, required):
    s = pick_subject(subjects)
    if s:
        y = safe_to_miss(s["attended"], s["held"], required, s["remaining"])
        pct = calculate_attendance(s["attended"], s["held"])
        print(f"\n{s['name']}: currently {fmt(pct).strip()}. You can miss {y} more class(es) "
              f"and still stay at or above {required:g}%.")


def do_recovery(subjects, required):
    s = pick_subject(subjects)
    if s:
        x = classes_needed(s["attended"], s["held"], required, s["remaining"])
        if x == 0:
            print(f"\n{s['name']}: already meets {required:g}%. No recovery needed.")
        elif x is None:
            print(f"\n{s['name']}: WARNING - recovery is impossible with the {s['remaining']} classes remaining.")
        else:
            print(f"\n{s['name']}: attend the next {x} class(es) in a row to reach {required:g}%.")


def do_projection(subjects, required):
    s = pick_subject(subjects)
    if s:
        p = project_semester(s["attended"], s["held"], s["remaining"])
        if p is None:
            print("  No classes held or remaining - nothing to project.")
            return
        print(f"\n{s['name']} at end of semester:")
        print(f"  Best case (attend all)   : {p['best']:.1f}%")
        print(f"  Worst case (miss all)    : {p['worst']:.1f}%")
        print(f"  At current rate          : {p['current_rate']:.1f}%  "
              f"(about {p['expected_attended']:.1f} of {s['remaining']} remaining)")
        verdict = "likely to be allowed" if p["current_rate"] >= required - 1e-9 else "NOT allowed at this rate"
        print(f"  Exam eligibility ({required:g}%): {verdict}")


def do_leave(subjects, timetable, required):
    if not timetable:
        print("  The timetable is empty. Add classes first (option 9).")
        return
    while True:
        start = ask_date("Leave start date (dd-mm-yyyy): ")
        end = ask_date("Leave end date   (dd-mm-yyyy): ")
        error = validate_date_range(start, end)
        if not error:
            break
        print(" ", error)
    results, days = leave_impact(subjects, timetable, start, end, required)
    print(f"\nLeave of {days} day(s): {start:%d-%m-%Y} to {end:%d-%m-%Y}")
    print(f"{'Subject':<20}{'Missed':>7}{'Before':>9}{'After':>9}   New status")
    print("-" * 60)
    for r in results:
        print(f"{r['name']:<20}{r['missed']:>7}{fmt(r['before']):>9}{fmt(r['after']):>9}   "
              f"{r['after_status']}" + ("  <-- drops!" if r["before"] is not None and r["after_status"] != r["before_status"] else ""))
    print("(Holidays are not handled - every weekday in the range counts as a class day.)")


def do_lab_theory(subjects):
    labs = [s for s in subjects if s["type"] == "Lab"]
    theory = [s for s in subjects if s["type"] == "Theory"]
    if not labs or not theory:
        print("  Need at least one Lab and one Theory subject.")
        return
    print("Pick a lab:")
    lab = pick_subject(labs)
    print("Pick a theory subject:")
    th = pick_subject(theory)
    print("\nEffect of missing ONE class:")
    for r in compare_lab_theory(lab, th):
        print(f"  {r['name']:<20}({r['type']}): {fmt(r['before']).strip()} -> {fmt(r['after']).strip()}  "
              f"(drop {r['drop']:.2f} points)")


def add_timetable_entry(subjects, timetable):
    for i, d in enumerate(WEEKDAYS, 1):
        print(f"  {i}. {d}")
    day = WEEKDAYS[ask_int("Day number: ", 1, 7) - 1]
    s = pick_subject(subjects)
    if s:
        entry = {day: [s["name"]]}
        errors = validate_timetable(entry, [x["name"] for x in subjects])
        if errors:
            print("  ", errors[0])
        else:
            timetable.setdefault(day, []).append(s["name"])
            print(f"  Added {s['name']} to {day}.")


def main():
    subjects = storage.load_subjects()
    timetable = storage.load_timetable()
    required = storage.load_required()
    print("Welcome to the Smart Attendance Planner!")
    for warning in storage.check_data(subjects, timetable):
        print("  WARNING:", warning)
    if any(s["held"] == 0 for s in subjects):
        print("  Note: some subjects have 0 classes held. Enter your attendance with option 2.")
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            choice = "0"
            print()
        if choice == "1":
            show_subjects(subjects, required)
        elif choice == "2":
            add_or_update(subjects)
        elif choice == "3":
            do_safe_to_miss(subjects, required)
        elif choice == "4":
            do_recovery(subjects, required)
        elif choice == "5":
            do_projection(subjects, required)
        elif choice == "6":
            do_leave(subjects, timetable, required)
        elif choice == "7":
            do_lab_theory(subjects)
        elif choice == "8":
            required = ask_float("New required percentage (1-100): ")
            print(f"  Required percentage set to {required:g}%.")
        elif choice == "9":
            add_timetable_entry(subjects, timetable)
        elif choice == "10":
            print("  Report saved to", storage.write_report(subjects, required))
        elif choice == "0":
            storage.save_subjects(subjects)
            storage.save_timetable(timetable)
            storage.save_required(required)
            print("Data saved. Goodbye!")
            break
        else:
            print("  Invalid option. Please enter a number from the menu.")


if __name__ == "__main__":
    main()
