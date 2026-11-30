"""storage.py - CSV/TXT data storage and report generation (Owner: Naman)."""
import csv
import os
from datetime import datetime

from validation import validate_timetable
from core import calculate_attendance, get_status
from planner import safe_to_miss, classes_needed, project_semester

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SUBJECTS_FILE = os.path.join(DATA_DIR, "subjects.csv")
TIMETABLE_FILE = os.path.join(DATA_DIR, "timetable.csv")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.txt")
REPORT_FILE = os.path.join(DATA_DIR, "attendance_report.txt")


def load_subjects(path=SUBJECTS_FILE):
    subjects = []
    if not os.path.exists(path):
        return subjects
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                subjects.append({
                    "name": row["name"].strip(), "type": row.get("type", "Theory").strip() or "Theory",
                    "attended": int(row["attended"]), "held": int(row["held"]),
                    "remaining": int(row["remaining"]),
                })
            except (KeyError, ValueError):
                print(f"  Skipped a bad row in {os.path.basename(path)}: {row}")
    return subjects


def save_subjects(subjects, path=SUBJECTS_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name", "type", "attended", "held", "remaining"])
        w.writeheader()
        w.writerows(subjects)


def load_timetable(path=TIMETABLE_FILE):
    """CSV rows are (day, subject); a subject listed twice on a day = two periods."""
    timetable = {}
    if not os.path.exists(path):
        return timetable
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            timetable.setdefault(row["day"].strip(), []).append(row["subject"].strip())
    return timetable


def save_timetable(timetable, path=TIMETABLE_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["day", "subject"])
        for day, subs in timetable.items():
            for s in subs:
                w.writerow([day, s])


def load_required(path=SETTINGS_FILE, default=75.0):
    try:
        with open(path, encoding="utf-8") as f:
            return float(f.read().strip())
    except (OSError, ValueError):
        return default


def save_required(value, path=SETTINGS_FILE):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(str(value))


def write_report(subjects, required, path=REPORT_FILE):
    """Automatic report generation: one block per subject, saved as a TXT file."""
    lines = ["SMART ATTENDANCE PLANNER - REPORT",
             f"Generated: {datetime.now():%d-%m-%Y %H:%M}", f"Required attendance: {required:g}%", "=" * 60]
    for s in sorted(subjects, key=lambda x: (calculate_attendance(x["attended"], x["held"]) or 0)):
        pct = calculate_attendance(s["attended"], s["held"])
        lines.append(f"{s['name']} ({s['type']}): {s['attended']}/{s['held']} held, {s['remaining']} remaining")
        if pct is None:
            lines += ["  No classes held yet.", ""]
            continue
        need = classes_needed(s["attended"], s["held"], required, s["remaining"])
        proj = project_semester(s["attended"], s["held"], s["remaining"])
        lines.append(f"  Attendance : {pct:.1f}%  [{get_status(pct, required)}]")
        lines.append(f"  Can miss   : {safe_to_miss(s['attended'], s['held'], required, s['remaining'])} more class(es)")
        lines.append("  Recovery   : " + ("not needed" if need == 0 else
                     "IMPOSSIBLE with classes remaining" if need is None else f"attend next {need} in a row"))
        if proj:
            lines.append(f"  Projection : best {proj['best']:.1f}% | worst {proj['worst']:.1f}% | "
                         f"current rate {proj['current_rate']:.1f}%")
        lines.append("")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def check_data(subjects, timetable):
    """Return warning strings if the timetable and subject list do not match."""
    return validate_timetable(timetable, [x["name"] for x in subjects])

