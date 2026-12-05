from __future__ import annotations

import csv
import json
import sqlite3
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output"

EXPECTED_HAND_CHECK_20 = {
    "STU001": (465, 93.0, 95.0, "PASS", "O", "1", "1"),
    "STU002": (465, 93.0, 92.0, "PASS", "O", "1", "1"),
    "STU003": (440, 88.0, 90.0, "PASS", "A+", "8", "9"),
    "STU004": (410, 82.0, 88.0, "PASS", "A+", "12", "14"),
    "STU005": (410, 82.0, 80.0, "PASS", "A+", "12", "14"),
    "STU006": (375, 75.0, 75.0, "PASS", "A", "25", "34"),
    "STU007": (430, 86.0, 74.5, "DETAINED", "DT", "", ""),
    "STU008": (324, 64.8, 62.0, "DETAINED", "DT", "", ""),
    "STU009": (338, 67.6, 85.0, "FAIL", "F", "", ""),
    "STU010": (288, 57.6, 65.0, "DETAINED", "DT", "", ""),
    "STU011": (311, 62.2, 82.0, "FAIL", "F", "", ""),
    "STU012": (288, 57.6, 84.0, "FAIL", "F", "", ""),
    "STU013": (200, 40.0, 78.0, "PASS", "C", "56", "75"),
    "STU014": (250, 50.0, 81.0, "PASS", "B", "54", "73"),
    "STU015": (300, 60.0, 86.0, "PASS", "B+", "39", "53"),
    "STU016": (350, 70.0, 89.0, "PASS", "A", "33", "46"),
    "STU017": (400, 80.0, 91.0, "PASS", "A+", "13", "16"),
    "STU018": (450, 90.0, 94.0, "PASS", "O", "4", "5"),
    "STU019": (234, 46.8, 79.0, "FAIL", "F", "", ""),
    "STU020": (184, 36.8, 55.0, "DETAINED", "DT", "", ""),
}


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TestStudentPerformancePipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.results = {r["student_id"]: r for r in load_csv(PROCESSED_DIR / "fact_student_results.csv")}
        cls.marks = load_csv(PROCESSED_DIR / "fact_student_marks.csv")
        cls.low_att = load_csv(OUTPUT_DIR / "low_attendance_list.csv")
        cls.toppers = load_csv(OUTPUT_DIR / "class_toppers.csv")
        cls.dq = json.loads((OUTPUT_DIR / "data_quality_report.json").read_text(encoding="utf-8"))

    def test_hand_check_20_students_exact_match(self) -> None:
        for sid, expected in EXPECTED_HAND_CHECK_20.items():
            row = self.results[sid]
            actual = (
                int(row["total_marks"]),
                float(row["overall_pct"]),
                float(row["overall_attendance_pct"]),
                row["pass_status"],
                row["overall_grade"],
                row["dense_rank"],
                row["standard_rank"],
            )
            self.assertEqual(actual, expected, f"Mismatch for {sid}: got {actual}, expected {expected}")

    def test_absent_marks_handling(self) -> None:
        absent_rows = {(m["student_id"], m["subject_code"]): m for m in self.marks if m["is_absent"] == "1"}
        self.assertIn(("STU009", "SUB102"), absent_rows)
        self.assertIn(("STU010", "SUB104"), absent_rows)
        self.assertIn(("STU011", "SUB105"), absent_rows)
        self.assertIn(("STU019", "SUB101"), absent_rows)
        self.assertIn(("STU019", "SUB103"), absent_rows)
        for key in [("STU009", "SUB102"), ("STU011", "SUB105")]:
            self.assertEqual(absent_rows[key]["external_marks"], "0")
            self.assertEqual(absent_rows[key]["subject_status"], "ABSENT")
            self.assertEqual(absent_rows[key]["subject_grade"], "AB")

    def test_low_attendance_threshold_and_list(self) -> None:
        low_ids = {r["student_id"] for r in self.low_att}
        self.assertNotIn("STU006", low_ids)
        self.assertIn("STU007", low_ids)
        self.assertIn("STU008", low_ids)
        self.assertIn("STU010", low_ids)
        self.assertIn("STU020", low_ids)
        for r in self.low_att:
            self.assertLess(float(r["overall_attendance_pct"]), 75.0)
            self.assertEqual(r["pass_status"], "DETAINED")

    def test_tie_in_rank_preserved(self) -> None:
        self.assertEqual(self.results["STU001"]["dense_rank"], "1")
        self.assertEqual(self.results["STU002"]["dense_rank"], "1")
        self.assertEqual(self.results["STU001"]["standard_rank"], "1")
        self.assertEqual(self.results["STU002"]["standard_rank"], "1")
        self.assertEqual(self.results["STU004"]["dense_rank"], self.results["STU005"]["dense_rank"])
        self.assertEqual(self.results["STU004"]["standard_rank"], self.results["STU005"]["standard_rank"])
        rank1_toppers = [t["student_id"] for t in self.toppers if t["dense_rank"] == "1"]
        self.assertEqual(sorted(rank1_toppers), ["STU001", "STU002"])

    def test_data_quality_quarantine_and_dedup(self) -> None:
        self.assertEqual(self.dq["students"]["clean_rows"], 120)
        self.assertEqual(self.dq["students"]["duplicates_removed"], 1)
        self.assertEqual(self.dq["marks"]["clean_rows"], 600)
        self.assertEqual(self.dq["marks"]["quarantined_rows"], 3)
        self.assertEqual(self.dq["attendance"]["clean_rows"], 2400)
        self.assertEqual(self.dq["attendance"]["quarantined_rows"], 1)

    def test_sql_window_rank_and_pass_rate_parity(self) -> None:
        conn = sqlite3.connect(":memory:")
        conn.execute(
            "CREATE TABLE results (student_id TEXT PRIMARY KEY, department TEXT, total_marks INT, overall_attendance_pct REAL, pass_status TEXT, dense_rank INT, standard_rank INT)"
        )
        for r in self.results.values():
            conn.execute(
                "INSERT INTO results VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    r["student_id"],
                    r["department"],
                    int(r["total_marks"]),
                    float(r["overall_attendance_pct"]),
                    r["pass_status"],
                    int(r["dense_rank"]) if r["dense_rank"] else None,
                    int(r["standard_rank"]) if r["standard_rank"] else None,
                ),
            )
        rows = conn.execute(
            """
            SELECT student_id,
                   DENSE_RANK() OVER (ORDER BY total_marks DESC) AS drnk,
                   RANK() OVER (ORDER BY total_marks DESC) AS srnk,
                   dense_rank,
                   standard_rank
            FROM results
            WHERE pass_status = 'PASS'
            """
        ).fetchall()
        self.assertEqual(len(rows), 75)
        for sid, drnk, srnk, csv_drnk, csv_srnk in rows:
            self.assertEqual(drnk, csv_drnk, f"SQL DENSE_RANK mismatch for {sid}")
            self.assertEqual(srnk, csv_srnk, f"SQL RANK mismatch for {sid}")


if __name__ == "__main__":
    unittest.main()
