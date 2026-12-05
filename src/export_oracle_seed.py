from __future__ import annotations

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUT_SQL = BASE_DIR / "sql" / "02_seed_all_data.sql"


def sql_str(val: str) -> str:
    return "'" + val.replace("'", "''") + "'"


def read_rows(filename: str) -> list[dict[str, str]]:
    with (PROCESSED_DIR / filename).open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    OUT_SQL.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = ["SET DEFINE OFF;", ""]

    for row in read_rows("dim_subject.csv"):
        lines.append(
            "INSERT INTO dim_subject (subject_code, subject_name, credits, max_internal, max_external, max_total) VALUES ("
            f"{sql_str(row['subject_code'])}, {sql_str(row['subject_name'])}, {row['credits']}, "
            f"{row['max_internal']}, {row['max_external']}, {row['max_total']});"
        )
    lines.append("")

    for row in read_rows("dim_student.csv"):
        lines.append(
            "INSERT INTO dim_student (student_id, roll_no, student_name, department, section, semester, academic_year, email) VALUES ("
            f"{sql_str(row['student_id'])}, {sql_str(row['roll_no'])}, {sql_str(row['student_name'])}, "
            f"{sql_str(row['department'])}, {sql_str(row['section'])}, {row['semester']}, "
            f"{sql_str(row['academic_year'])}, {sql_str(row['email'])});"
        )
    lines.append("")

    for row in read_rows("fact_attendance_monthly.csv"):
        lines.append(
            "INSERT INTO fact_attendance_monthly (student_id, subject_code, month_code, classes_held, classes_attended, attendance_pct) VALUES ("
            f"{sql_str(row['student_id'])}, {sql_str(row['subject_code'])}, {sql_str(row['month'])}, "
            f"{row['classes_held']}, {row['classes_attended']}, {row['attendance_pct']});"
        )
    lines.append("")

    for row in read_rows("fact_student_marks.csv"):
        lines.append(
            "INSERT INTO fact_student_marks (student_id, subject_code, internal_marks, external_marks, total_marks, "
            "is_absent, exam_status, subject_status, subject_grade, exam_date, subj_classes_held, subj_classes_attended, subj_attendance_pct) VALUES ("
            f"{sql_str(row['student_id'])}, {sql_str(row['subject_code'])}, {row['internal_marks']}, {row['external_marks']}, {row['total_marks']}, "
            f"{row['is_absent']}, {sql_str(row['exam_status'])}, {sql_str(row['subject_status'])}, {sql_str(row['subject_grade'])}, "
            f"DATE {sql_str(row['exam_date'])}, {row['subj_classes_held']}, {row['subj_classes_attended']}, {row['subj_attendance_pct']});"
        )

    lines.extend(["", "COMMIT;", ""])
    OUT_SQL.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_SQL} ({len(lines)} lines)")


if __name__ == "__main__":
    main()
