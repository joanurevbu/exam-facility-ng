import unittest
from exam_facility_ng import (
    analyze_exam,
    analyze_question,
    check_teacher_cover,
    format_markdown_table,
    split_bill_naira,
)


class ExamFacilityTests(unittest.TestCase):
    def test_ss3_case_study_triage(self):
        rows = [
            {
                "Maths Q1": 10.0 if i < 30 else None,
                "Chem Q4": 2.9 if i < 28 else None,
                "Maths Q7": 7.0 if i == 0 else None,
            }
            for i in range(36)
        ]
        reports = analyze_exam({"Maths Q1": 12.0, "Chem Q4": 12.0, "Maths Q7": 12.0}, rows)
        by_q = {r.question: r for r in reports}

        self.assertAlmostEqual(by_q["Maths Q1"].attempt_rate_pct, 83.33, places=1)
        self.assertAlmostEqual(by_q["Maths Q1"].facility_index_pct, 83.33, places=1)
        self.assertEqual(by_q["Maths Q1"].action, "reinforce")

        self.assertAlmostEqual(by_q["Chem Q4"].attempt_rate_pct, 77.78, places=1)
        self.assertAlmostEqual(by_q["Chem Q4"].facility_index_pct, 24.17, places=1)
        self.assertEqual(by_q["Chem Q4"].action, "reteach_worked_steps")

        self.assertAlmostEqual(by_q["Maths Q7"].attempt_rate_pct, 2.78, places=1)
        self.assertIsNone(by_q["Maths Q7"].facility_index_pct)
        self.assertEqual(by_q["Maths Q7"].action, "untested_avoidance_check")

        md = format_markdown_table(reports)
        self.assertIn("Maths Q7", md)
        self.assertIn("untested_avoidance_check", md)

    def test_validation_guards(self):
        with self.assertRaises(ValueError):
            analyze_question("Q1", 0, [5])
        with self.assertRaises(ValueError):
            analyze_question("Q1", 10, [11])

    def test_teacher_cover_readiness(self):
        ok = check_teacher_cover(
            lesson_plan_ready=True,
            seating_chart_ready=True,
            register_accessible=True,
            reserve_teacher_confirmed=True,
        )
        self.assertTrue(ok.ready)
        self.assertEqual(ok.missing, ())

        not_ok = check_teacher_cover(
            lesson_plan_ready=True,
            seating_chart_ready=False,
            register_accessible=True,
            reserve_teacher_confirmed=False,
        )
        self.assertFalse(not_ok.ready)
        self.assertEqual(not_ok.missing, ("seating_chart_ready", "reserve_teacher_confirmed"))

    def test_split_bill_naira_exact(self):
        parts = split_bill_naira(60_000, 7)
        self.assertEqual(sum(parts), 60_000)
        self.assertEqual(len(parts), 7)
        self.assertLessEqual(max(parts) - min(parts), 1)


if __name__ == "__main__":
    unittest.main()
