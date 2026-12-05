from __future__ import annotations

import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output"

ATTENDANCE_THRESHOLD_PCT = 75.00
SUBJECT_PASS_MARKS = 40
MAX_INTERNAL = 30
MAX_EXTERNAL = 70

SUBJECTS = [
    {"subject_code": "SUB101", "subject_name": "Data Structures & Algorithms", "credits": 4, "max_internal": 30, "max_external": 70, "max_total": 100},
    {"subject_code": "SUB102", "subject_name": "Database Management Systems", "credits": 4, "max_internal": 30, "max_external": 70, "max_total": 100},
    {"subject_code": "SUB103", "subject_name": "Python Programming", "credits": 3, "max_internal": 30, "max_external": 70, "max_total": 100},
    {"subject_code": "SUB104", "subject_name": "Operating Systems", "credits": 4, "max_internal": 30, "max_external": 70, "max_total": 100},
    {"subject_code": "SUB105", "subject_name": "Discrete Mathematics", "credits": 3, "max_internal": 30, "max_external": 70, "max_total": 100},
]
VALID_SUBJECT_CODES = {s["subject_code"] for s in SUBJECTS}


@dataclass
class QualityMetrics:
    raw_students: int = 0
    clean_students: int = 0
    duplicate_students_removed: int = 0
    whitespace_or_case_fixed: int = 0
    missing_emails_filled: int = 0

    raw_marks: int = 0
    clean_marks: int = 0
    duplicate_marks_removed: int = 0
    absent_marks_normalized: int = 0
    quarantined_marks: int = 0

    raw_attendance: int = 0
    clean_attendance: int = 0
    duplicate_attendance_removed: int = 0
    quarantined_attendance: int = 0


def letter_grade_for_pct(pct: float) -> tuple[str, int]:
    if pct >= 90.0:
        return "O", 10
    if pct >= 80.0:
        return "A+", 9
    if pct >= 70.0:
        return "A", 8
    if pct >= 60.0:
        return "B+", 7
    if pct >= 50.0:
        return "B", 6
    if pct >= 40.0:
        return "C", 5
    return "F", 0


def subject_letter_grade(total_marks: int, is_absent: int) -> str:
    if is_absent == 1:
        return "AB"
    if total_marks < SUBJECT_PASS_MARKS:
        return "F"
    grade, _ = letter_grade_for_pct(float(total_marks))
    return grade


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def clean_students(rows: list[dict[str, str]], metrics: QualityMetrics) -> dict[str, dict[str, str]]:
    metrics.raw_students = len(rows)
    seen: dict[str, dict[str, str]] = {}
    for row in rows:
        sid = row["student_id"].strip().upper()
        if sid in seen:
            metrics.duplicate_students_removed += 1
            continue

        raw_name = row["student_name"]
        clean_name = " ".join(raw_name.strip().split()).title()
        raw_dept = row["department"]
        clean_dept = raw_dept.strip().upper()
        if raw_name != clean_name or raw_dept != clean_dept:
            metrics.whitespace_or_case_fixed += 1

        email = row["email"].strip().lower()
        if not email:
            email = f"missing.{sid.lower()}@college.edu"
            metrics.missing_emails_filled += 1

        seen[sid] = {
            "student_id": sid,
            "roll_no": row["roll_no"].strip().upper(),
            "student_name": clean_name,
            "department": clean_dept,
            "section": row["section"].strip().upper(),
            "semester": row["semester"].strip(),
            "academic_year": row["academic_year"].strip(),
            "email": email,
        }
    metrics.clean_students = len(seen)
    return seen


def clean_marks(
    rows: list[dict[str, str]],
    valid_students: set[str],
    metrics: QualityMetrics,
    quarantine: list[dict[str, str]],
) -> list[dict[str, Any]]:
    metrics.raw_marks = len(rows)
    seen_keys: set[tuple[str, str]] = set()
    cleaned: list[dict[str, Any]] = []

    for row in rows:
        sid = row["student_id"].strip().upper()
        subj = row["subject_code"].strip().upper()

        if sid not in valid_students:
            metrics.quarantined_marks += 1
            quarantine.append({"source": "marks", "reason": "orphan_student_id", "raw": json.dumps(row)})
            continue
        if subj not in VALID_SUBJECT_CODES:
            metrics.quarantined_marks += 1
            quarantine.append({"source": "marks", "reason": "invalid_subject_code", "raw": json.dumps(row)})
            continue

        try:
            internal = int(row["internal_marks"].strip())
        except ValueError:
            metrics.quarantined_marks += 1
            quarantine.append({"source": "marks", "reason": "non_numeric_internal", "raw": json.dumps(row)})
            continue

        ext_raw = row["external_marks"].strip().upper()
        is_absent = 1 if ext_raw in ("", "AB", "ABSENT") else 0
        if is_absent:
            external = 0
        else:
            try:
                external = int(ext_raw)
            except ValueError:
                metrics.quarantined_marks += 1
                quarantine.append({"source": "marks", "reason": "invalid_external_value", "raw": json.dumps(row)})
                continue

        if not (0 <= internal <= MAX_INTERNAL) or not (0 <= external <= MAX_EXTERNAL):
            metrics.quarantined_marks += 1
            quarantine.append({"source": "marks", "reason": "marks_out_of_range", "raw": json.dumps(row)})
            continue

        key = (sid, subj)
        if key in seen_keys:
            metrics.duplicate_marks_removed += 1
            continue
        seen_keys.add(key)

        if is_absent:
            metrics.absent_marks_normalized += 1

        total = internal + external
        subj_status = "ABSENT" if is_absent else ("PASS" if total >= SUBJECT_PASS_MARKS else "FAIL")
        cleaned.append({
            "student_id": sid,
            "subject_code": subj,
            "internal_marks": internal,
            "external_marks": external,
            "total_marks": total,
            "is_absent": is_absent,
            "exam_status": "ABSENT" if is_absent else "PRESENT",
            "subject_status": subj_status,
            "subject_grade": subject_letter_grade(total, is_absent),
            "exam_date": row["exam_date"].strip(),
        })

    metrics.clean_marks = len(cleaned)
    return cleaned


def clean_attendance(
    rows: list[dict[str, str]],
    valid_students: set[str],
    metrics: QualityMetrics,
    quarantine: list[dict[str, str]],
) -> list[dict[str, Any]]:
    metrics.raw_attendance = len(rows)
    seen_keys: set[tuple[str, str, str]] = set()
    cleaned: list[dict[str, Any]] = []

    for row in rows:
        sid = row["student_id"].strip().upper()
        subj = row["subject_code"].strip().upper()
        month = row["month"].strip()

        if sid not in valid_students or subj not in VALID_SUBJECT_CODES:
            metrics.quarantined_attendance += 1
            quarantine.append({"source": "attendance", "reason": "invalid_fk", "raw": json.dumps(row)})
            continue

        try:
            held = int(row["classes_held"].strip())
            attended = int(row["classes_attended"].strip())
        except ValueError:
            metrics.quarantined_attendance += 1
            quarantine.append({"source": "attendance", "reason": "non_numeric_attendance", "raw": json.dumps(row)})
            continue

        if held <= 0 or attended < 0 or attended > held:
            metrics.quarantined_attendance += 1
            quarantine.append({"source": "attendance", "reason": "invalid_attendance_bounds", "raw": json.dumps(row)})
            continue

        key = (sid, subj, month)
        if key in seen_keys:
            metrics.duplicate_attendance_removed += 1
            continue
        seen_keys.add(key)

        cleaned.append({
            "student_id": sid,
            "subject_code": subj,
            "month": month,
            "classes_held": held,
            "classes_attended": attended,
            "attendance_pct": round((attended / held) * 100.0, 2),
        })

    metrics.clean_attendance = len(cleaned)
    return cleaned


def merge_and_compute_results(
    students: dict[str, dict[str, str]],
    marks: list[dict[str, Any]],
    attendance: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    subj_att_totals: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    stu_att_totals: dict[str, list[int]] = defaultdict(lambda: [0, 0])

    for a in attendance:
        skey = (a["student_id"], a["subject_code"])
        subj_att_totals[skey][0] += a["classes_held"]
        subj_att_totals[skey][1] += a["classes_attended"]
        stu_att_totals[a["student_id"]][0] += a["classes_held"]
        stu_att_totals[a["student_id"]][1] += a["classes_attended"]

    marks_by_student: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for m in marks:
        held, attended = subj_att_totals[(m["student_id"], m["subject_code"])]
        subj_pct = round((attended / held) * 100.0, 2) if held > 0 else 0.0
        m["subj_classes_held"] = held
        m["subj_classes_attended"] = attended
        m["subj_attendance_pct"] = subj_pct
        marks_by_student[m["student_id"]].append(m)

    results: list[dict[str, Any]] = []
    for sid, stu in sorted(students.items()):
        stu_marks = marks_by_student[sid]
        total_obtained = sum(m["total_marks"] for m in stu_marks)
        max_total = len(stu_marks) * 100
        overall_pct = round((total_obtained / max_total) * 100.0, 2) if max_total > 0 else 0.0

        held, attended = stu_att_totals[sid]
        att_pct = round((attended / held) * 100.0, 2) if held > 0 else 0.0
        att_status = "LOW_ATTENDANCE" if att_pct < ATTENDANCE_THRESHOLD_PCT else "ELIGIBLE"

        absent_count = sum(1 for m in stu_marks if m["is_absent"] == 1)
        failed_subj_count = sum(1 for m in stu_marks if m["is_absent"] == 0 and m["total_marks"] < SUBJECT_PASS_MARKS)

        if att_pct < ATTENDANCE_THRESHOLD_PCT:
            pass_status = "DETAINED"
            overall_grade = "DT"
            grade_point = 0
        elif absent_count > 0:
            pass_status = "FAIL"
            overall_grade = "F"
            grade_point = 0
        elif failed_subj_count > 0:
            pass_status = "FAIL"
            overall_grade = "F"
            grade_point = 0
        else:
            pass_status = "PASS"
            overall_grade, grade_point = letter_grade_for_pct(overall_pct)

        results.append({
            "student_id": sid,
            "roll_no": stu["roll_no"],
            "student_name": stu["student_name"],
            "department": stu["department"],
            "section": stu["section"],
            "total_marks": total_obtained,
            "max_marks": max_total,
            "overall_pct": overall_pct,
            "total_classes_held": held,
            "total_classes_attended": attended,
            "overall_attendance_pct": att_pct,
            "attendance_status": att_status,
            "absent_subjects": absent_count,
            "failed_subjects": failed_subj_count,
            "pass_status": pass_status,
            "overall_grade": overall_grade,
            "grade_point": grade_point,
            "dense_rank": "",
            "standard_rank": "",
        })

    passing = sorted(
        [r for r in results if r["pass_status"] == "PASS"],
        key=lambda r: (-r["total_marks"], r["student_id"]),
    )
    prev_score: int | None = None
    dense_r = 0
    for idx, r in enumerate(passing, start=1):
        if r["total_marks"] != prev_score:
            dense_r += 1
            std_r = idx
            prev_score = r["total_marks"]
        r["dense_rank"] = dense_r
        r["standard_rank"] = std_r

    return marks, results


def write_data_quality_report(metrics: QualityMetrics, quarantine: list[dict[str, str]]) -> None:
    payload = {
        "students": {
            "raw_rows": metrics.raw_students,
            "clean_rows": metrics.clean_students,
            "duplicates_removed": metrics.duplicate_students_removed,
            "whitespace_or_case_fixed": metrics.whitespace_or_case_fixed,
            "missing_emails_filled": metrics.missing_emails_filled,
        },
        "marks": {
            "raw_rows": metrics.raw_marks,
            "clean_rows": metrics.clean_marks,
            "duplicates_removed": metrics.duplicate_marks_removed,
            "absent_marks_normalized": metrics.absent_marks_normalized,
            "quarantined_rows": metrics.quarantined_marks,
        },
        "attendance": {
            "raw_rows": metrics.raw_attendance,
            "clean_rows": metrics.clean_attendance,
            "duplicates_removed": metrics.duplicate_attendance_removed,
            "quarantined_rows": metrics.quarantined_attendance,
        },
    }
    (OUTPUT_DIR / "data_quality_report.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md_lines = [
        "# Data Quality Report — Student Performance & Attendance",
        "",
        "## 1. Ingestion & Cleaning Summary",
        "",
        "| Dataset | Raw Rows | Clean Rows | Duplicates Removed | Quarantined Rows | Other Fixes |",
        "| :--- | ---: | ---: | ---: | ---: | :--- |",
        f"| Student Master | {metrics.raw_students} | {metrics.clean_students} | {metrics.duplicate_students_removed} | 0 | {metrics.whitespace_or_case_fixed} case/trim, {metrics.missing_emails_filled} missing emails |",
        f"| Subject Marks | {metrics.raw_marks} | {metrics.clean_marks} | {metrics.duplicate_marks_removed} | {metrics.quarantined_marks} | {metrics.absent_marks_normalized} absent marks normalized (`AB`/blank -> `0`, `is_absent=1`) |",
        f"| Monthly Attendance | {metrics.raw_attendance} | {metrics.clean_attendance} | {metrics.duplicate_attendance_removed} | {metrics.quarantined_attendance} | Validated `0 <= attended <= held` |",
        "",
        "## 2. Quarantined Records Log",
        "",
        "| Source | Reason | Raw Record |",
        "| :--- | :--- | :--- |",
    ]
    for q in quarantine:
        md_lines.append(f"| `{q['source']}` | `{q['reason']}` | `{q['raw']}` |")

    (OUTPUT_DIR / "data_quality_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def run_pipeline() -> dict[str, Any]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    metrics = QualityMetrics()
    quarantine: list[dict[str, str]] = []

    students = clean_students(read_csv(RAW_DIR / "student_master.csv"), metrics)
    valid_ids = set(students.keys())
    marks = clean_marks(read_csv(RAW_DIR / "student_marks_raw.csv"), valid_ids, metrics, quarantine)
    attendance = clean_attendance(read_csv(RAW_DIR / "student_attendance_raw.csv"), valid_ids, metrics, quarantine)

    merged_marks, student_results = merge_and_compute_results(students, marks, attendance)

    write_csv(
        PROCESSED_DIR / "dim_student.csv",
        ["student_id", "roll_no", "student_name", "department", "section", "semester", "academic_year", "email"],
        [students[k] for k in sorted(students.keys())],
    )
    write_csv(
        PROCESSED_DIR / "dim_subject.csv",
        ["subject_code", "subject_name", "credits", "max_internal", "max_external", "max_total"],
        SUBJECTS,
    )
    write_csv(
        PROCESSED_DIR / "fact_attendance_monthly.csv",
        ["student_id", "subject_code", "month", "classes_held", "classes_attended", "attendance_pct"],
        attendance,
    )
    write_csv(
        PROCESSED_DIR / "fact_student_marks.csv",
        [
            "student_id", "subject_code", "internal_marks", "external_marks", "total_marks",
            "is_absent", "exam_status", "subject_status", "subject_grade", "exam_date",
            "subj_classes_held", "subj_classes_attended", "subj_attendance_pct",
        ],
        merged_marks,
    )
    write_csv(
        PROCESSED_DIR / "fact_student_results.csv",
        [
            "student_id", "roll_no", "student_name", "department", "section",
            "total_marks", "max_marks", "overall_pct", "total_classes_held",
            "total_classes_attended", "overall_attendance_pct", "attendance_status",
            "absent_subjects", "failed_subjects", "pass_status", "overall_grade",
            "grade_point", "dense_rank", "standard_rank",
        ],
        student_results,
    )

    low_att = sorted(
        [r for r in student_results if r["overall_attendance_pct"] < ATTENDANCE_THRESHOLD_PCT],
        key=lambda r: (r["overall_attendance_pct"], r["student_id"]),
    )
    write_csv(
        OUTPUT_DIR / "low_attendance_list.csv",
        [
            "student_id", "roll_no", "student_name", "department", "section",
            "total_classes_held", "total_classes_attended", "overall_attendance_pct",
            "overall_pct", "pass_status", "overall_grade",
        ],
        [{k: r[k] for k in [
            "student_id", "roll_no", "student_name", "department", "section",
            "total_classes_held", "total_classes_attended", "overall_attendance_pct",
            "overall_pct", "pass_status", "overall_grade",
        ]} for r in low_att],
    )

    toppers = sorted(
        [r for r in student_results if r["pass_status"] == "PASS" and int(r["dense_rank"]) <= 10],
        key=lambda r: (int(r["dense_rank"]), r["student_id"]),
    )
    write_csv(
        OUTPUT_DIR / "class_toppers.csv",
        [
            "dense_rank", "standard_rank", "student_id", "roll_no", "student_name",
            "department", "section", "total_marks", "overall_pct",
            "overall_attendance_pct", "overall_grade",
        ],
        [{k: r[k] for k in [
            "dense_rank", "standard_rank", "student_id", "roll_no", "student_name",
            "department", "section", "total_marks", "overall_pct",
            "overall_attendance_pct", "overall_grade",
        ]} for r in toppers],
    )

    write_csv(OUTPUT_DIR / "quarantined_records.csv", ["source", "reason", "raw"], quarantine)
    write_data_quality_report(metrics, quarantine)

    return {
        "students": len(student_results),
        "pass_count": sum(1 for r in student_results if r["pass_status"] == "PASS"),
        "fail_count": sum(1 for r in student_results if r["pass_status"] == "FAIL"),
        "detained_count": sum(1 for r in student_results if r["pass_status"] == "DETAINED"),
        "low_attendance_count": len(low_att),
        "quarantined_total": len(quarantine),
    }


if __name__ == "__main__":
    print(json.dumps(run_pipeline(), indent=2))
