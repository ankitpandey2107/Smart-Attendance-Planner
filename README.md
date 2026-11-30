# Smart Attendance Planner
2026CSAE100 - Computational Thinking and Programming | Section 40
Team: Ankit Pandey (Leader, S26CSEU2850), Krishna Mudgal (S26CSEU2842), Naman (S26CSEU2874)

##  Install
    pip install matplotlib
    
## Run
    python main.py                 # interactive menu
    python test_attendance.py      # 21 automated tests
    python charts.py               # makes data/attendance_chart.png (needs matplotlib)

## Files
| File | Purpose | Owner |
|---|---|---|
| main.py | Menu loop, integration, output | Ankit |
| core.py | calculate_attendance, get_status, leave_impact | Ankit |
| planner.py | safe_to_miss, classes_needed, project_semester, compare_lab_theory | Krishna |
| validation.py | validate_input + all console input helpers | Naman |
| storage.py | CSV/TXT load-save, report generation | Naman |
| test_attendance.py | normal / boundary / invalid tests | Naman + Krishna |
| charts.py | bar chart for data interpretation | Naman |
| data/ | subjects.csv, timetable.csv, settings.txt, report, chart | all |

## Status rules (R = required %)
Safe: % >= R+5 | Warning: R <= % < R+5 | Danger: % < R
