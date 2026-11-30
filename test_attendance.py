"""Test cases: normal, boundary and invalid (Owner: Naman; planner tests reviewed by Krishna)."""
import unittest
from datetime import date

from core import calculate_attendance, get_status, leave_impact
from planner import safe_to_miss, classes_needed, project_semester, compare_lab_theory
from validation import validate_input, validate_required, validate_date_range, validate_timetable, parse_date


class TestCore(unittest.TestCase):
    def test_percentage_normal(self):
        self.assertAlmostEqual(calculate_attendance(21, 30), 70.0)

    def test_zero_held_no_crash(self):                       # boundary
        self.assertIsNone(calculate_attendance(0, 0))

    def test_status_rules(self):
        self.assertEqual(get_status(83.3, 75), "Safe")
        self.assertEqual(get_status(77, 75), "Warning")
        self.assertEqual(get_status(70, 75), "Danger")
        self.assertEqual(get_status(75, 75), "Warning")      # exactly R
        self.assertEqual(get_status(80, 75), "Safe")         # exactly R+5
        self.assertEqual(get_status(None, 75), "No data")

    def test_leave_impact(self):
        subjects = [{"name": "Maths", "attended": 30, "held": 36, "remaining": 20},
                    {"name": "Physics", "attended": 21, "held": 30, "remaining": 20}]
        tt = {"Monday": ["Maths", "Physics"], "Tuesday": ["Maths"]}
        res, days = leave_impact(subjects, tt, date(2026, 12, 7), date(2026, 12, 8), 75)  # Mon-Tue
        self.assertEqual(days, 2)
        self.assertEqual(res[0]["missed"], 2)
        self.assertEqual(res[1]["missed"], 1)
        self.assertAlmostEqual(res[0]["after"], 30 / 38 * 100)


class TestPlanner(unittest.TestCase):
    def test_safe_to_miss_example(self):
        self.assertEqual(safe_to_miss(30, 36, 75), 4)       # 30/40 = 75%

    def test_safe_to_miss_when_already_below(self):
        self.assertEqual(safe_to_miss(21, 30, 75), 0)

    def test_safe_to_miss_zero_held(self):
        self.assertEqual(safe_to_miss(0, 0, 75), 0)

    def test_safe_to_miss_capped_by_remaining(self):
        self.assertEqual(safe_to_miss(30, 36, 75, remaining=2), 2)

    def test_classes_needed_example(self):
        self.assertEqual(classes_needed(21, 30, 75), 6)      # 27/36 = 75%

    def test_classes_needed_already_ok(self):
        self.assertEqual(classes_needed(30, 36, 75), 0)

    def test_classes_needed_impossible(self):
        self.assertIsNone(classes_needed(21, 30, 75, remaining=3))
        self.assertIsNone(classes_needed(29, 30, 100))       # 100% can never be recovered

    def test_projection_example(self):
        p = project_semester(21, 30, 25)
        self.assertAlmostEqual(p["expected_attended"], 17.5)
        self.assertAlmostEqual(p["best"], 46 / 55 * 100)
        self.assertAlmostEqual(p["worst"], 21 / 55 * 100)
        self.assertAlmostEqual(p["current_rate"], 70.0)

    def test_lab_hurts_more_than_theory(self):
        lab = {"name": "Lab", "type": "Lab", "attended": 7, "held": 8}
        th = {"name": "Maths", "type": "Theory", "attended": 35, "held": 40}
        r = compare_lab_theory(lab, th)
        self.assertGreater(r[0]["drop"], r[1]["drop"])


class TestValidation(unittest.TestCase):
    def test_valid_subject(self):
        self.assertEqual(validate_input("Maths", 21, 30, 25), [])

    def test_attended_greater_than_held(self):
        self.assertTrue(validate_input("Maths", 31, 30, 25))

    def test_negative_and_non_integer(self):
        self.assertTrue(validate_input("Maths", -1, 30, 25))
        self.assertTrue(validate_input("Maths", 5, 30.5, 25))

    def test_empty_and_duplicate_name(self):
        self.assertTrue(validate_input("  ", 1, 2, 3))
        self.assertTrue(validate_input("maths", 1, 2, 3, existing_names=["Maths"]))

    def test_required_range(self):
        self.assertIsNone(validate_required(75))
        self.assertIsNotNone(validate_required(0))
        self.assertIsNotNone(validate_required(101))

    def test_date_range(self):
        self.assertIsNotNone(validate_date_range(date(2026, 12, 8), date(2026, 12, 7)))
        self.assertIsNone(validate_date_range(date(2026, 12, 7), date(2026, 12, 7)))

    def test_bad_date_text(self):
        with self.assertRaises(ValueError):
            parse_date("2026/12/07")

    def test_timetable_unknown_subject(self):
        self.assertTrue(validate_timetable({"Monday": ["Unknown Subject"]}, ["Maths"]))
        self.assertTrue(validate_timetable({"Funday": ["Maths"]}, ["Maths"]))



class TestDataFiles(unittest.TestCase):
    """The real data files must be consistent so the program never starts with errors."""
    def test_timetable_matches_subjects(self):
        import storage
        subjects = storage.load_subjects()
        timetable = storage.load_timetable()
        self.assertTrue(subjects)
        self.assertEqual(storage.check_data(subjects, timetable), [])

    def test_stored_counts_are_valid(self):
        import storage
        for s in storage.load_subjects():
            self.assertEqual(validate_input(s["name"], s["attended"], s["held"], s["remaining"]), [])

    def test_report_works_with_zero_classes(self):
        import storage, tempfile, os
        zero = [{"name": "X", "type": "Theory", "attended": 0, "held": 0, "remaining": 0}]
        path = os.path.join(tempfile.mkdtemp(), "r.txt")
        storage.write_report(zero, 75.0, path)
        self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    unittest.main(verbosity=2)
