"""charts.py - Simple data visualisation for EL Activity 7 (Owner: Naman). Needs matplotlib."""
import os
import storage
from core import calculate_attendance

def make_charts(out_dir=storage.DATA_DIR):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed. Run: pip install matplotlib")
        return None
    subjects = storage.load_subjects()
    required = storage.load_required()
    names = [s["name"] for s in subjects]
    pcts = [calculate_attendance(s["attended"], s["held"]) or 0 for s in subjects]
    colours = ["#2e7d32" if p >= required + 5 else "#f9a825" if p >= required else "#c62828" for p in pcts]
    plt.figure(figsize=(8, 4.5))
    plt.bar(names, pcts, color=colours)
    plt.axhline(required, color="black", linestyle="--", label=f"Required {required:g}%")
    plt.ylabel("Attendance %"); plt.title("Subject-wise attendance and status"); plt.legend()
    plt.xticks(rotation=20); plt.tight_layout()
    path = os.path.join(out_dir, "attendance_chart.png")
    plt.savefig(path, dpi=150)
    return path

if __name__ == "__main__":
    path = make_charts()
    if path:
        print("Saved:", path)
