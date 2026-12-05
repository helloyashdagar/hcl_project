from __future__ import annotations

import csv
import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

SUBJECTS = [
    ("SUB101", "Data Structures & Algorithms", 4),
    ("SUB102", "Database Management Systems", 4),
    ("SUB103", "Python Programming", 3),
    ("SUB104", "Operating Systems", 4),
    ("SUB105", "Discrete Mathematics", 3),
]

DEPARTMENTS = ["CS", "IT", "ECE"]
MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04"]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Diya", "Ananya", "Aadhya", "Saanvi", "Pari", "Myra",
    "Ira", "Meera", "Riya", "Kavya", "Rohan", "Kabir", "Nikhil", "Siddharth",
    "Pranav", "Tanvi", "Sneha", "Neha", "Pooja", "Shreya",
]
LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Gupta", "Mehta", "Nair", "Reddy", "Iyer",
    "Kulkarni", "Joshi", "Singh", "Yadav", "Malhotra", "Kapoor", "Bhatia",
    "Choudhary", "Agarwal", "Desai", "Rao", "Mishra",
]


def build_students() -> list[dict[str, str]]:
    students = []
    for idx in range(1, 121):
        sid = f"STU{idx:03d}"
        dept = DEPARTMENTS[(idx - 1) % len(DEPARTMENTS)]
        section = "A" if ((idx - 1) // len(DEPARTMENTS)) % 2 == 0 else "B"
        if idx <= 20:
            dept = "CS" if idx <= 10 else "IT"
            section = "A"
        fname = FIRST_NAMES[(idx * 3 + 1) % len(FIRST_NAMES)]
        lname = LAST_NAMES[(idx * 5 + 2) % len(LAST_NAMES)]
        full_name = f"{fname} {lname}"
        email = f"{fname.lower()}.{lname.lower()}.{idx:03d}@college.edu"

        if idx in (25, 67):
            full_name = f"  {full_name.lower()}  "
        if idx in (44, 88):
            dept = dept.lower()

        students.append({
            "student_id": sid,
            "roll_no": f"2024{dept.upper()}{idx:03d}",
            "student_name": full_name,
            "department": dept,
            "section": section,
            "semester": "4",
            "academic_year": "2025-26",
            "email": email if idx != 73 else "",
        })
    return students


def hand_check_profiles() -> dict[str, dict]:
    return {
        "STU001": {"marks": [(28, 66), (27, 65), (29, 64), (28, 65), (27, 66)], "att": (190, 200)},
        "STU002": {"marks": [(29, 65), (26, 66), (28, 65), (27, 66), (28, 65)], "att": (184, 200)},
        "STU003": {"marks": [(26, 62), (27, 61), (26, 62), (25, 63), (26, 62)], "att": (180, 200)},
        "STU004": {"marks": [(25, 57), (24, 58), (25, 57), (24, 58), (25, 57)], "att": (176, 200)},
        "STU005": {"marks": [(26, 56), (25, 57), (24, 58), (25, 57), (24, 58)], "att": (160, 200)},
        "STU006": {"marks": [(22, 53), (23, 52), (22, 53), (23, 52), (22, 53)], "att": (150, 200)},
        "STU007": {"marks": [(27, 60), (26, 59), (28, 58), (27, 59), (26, 60)], "att": (149, 200)},
        "STU008": {"marks": [(20, 45), (21, 44), (20, 46), (19, 45), (20, 44)], "att": (124, 200)},
        "STU009": {"marks": [(25, 55), (24, "AB"), (26, 54), (25, 53), (24, 52)], "att": (170, 200)},
        "STU010": {"marks": [(22, 48), (21, 47), (20, 46), (18, "absent"), (21, 45)], "att": (130, 200)},
        "STU011": {"marks": [(24, 50), (23, 49), (24, 48), (22, 51), (20, "")], "att": (164, 200)},
        "STU012": {"marks": [(22, 42), (21, 41), (15, 24), (20, 40), (21, 42)], "att": (168, 200)},
        "STU013": {"marks": [(15, 25), (14, 26), (16, 24), (15, 25), (14, 26)], "att": (156, 200)},
        "STU014": {"marks": [(18, 32), (17, 33), (18, 32), (17, 33), (18, 32)], "att": (162, 200)},
        "STU015": {"marks": [(20, 40), (21, 39), (20, 40), (21, 39), (20, 40)], "att": (172, 200)},
        "STU016": {"marks": [(22, 48), (23, 47), (22, 48), (23, 47), (22, 48)], "att": (178, 200)},
        "STU017": {"marks": [(25, 55), (24, 56), (25, 55), (24, 56), (25, 55)], "att": (182, 200)},
        "STU018": {"marks": [(27, 63), (28, 62), (27, 63), (28, 62), (27, 63)], "att": (188, 200)},
        "STU019": {"marks": [(20, "AB"), (21, 45), (19, "AB"), (22, 44), (20, 43)], "att": (158, 200)},
        "STU020": {"marks": [(10, 18), (12, 22), (15, 30), (14, 28), (11, 24)], "att": (110, 200)},
    }


def generate() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(2026)

    students = build_students()
    profiles = hand_check_profiles()

    master_fields = [
        "student_id", "roll_no", "student_name", "department",
        "section", "semester", "academic_year", "email",
    ]
    with (RAW_DIR / "student_master.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=master_fields)
        writer.writeheader()
        for row in students:
            writer.writerow(row)
        writer.writerow(students[34])

    marks_rows = []
    for s in students:
        sid = s["student_id"]
        if sid in profiles:
            subj_marks = profiles[sid]["marks"]
        else:
            tier = rng.choices(["top", "good", "avg", "low"], weights=[15, 35, 35, 15])[0]
            subj_marks = []
            for _ in SUBJECTS:
                if rng.random() < 0.03:
                    internal = rng.randint(15, 25)
                    external: int | str = rng.choice(["AB", "absent", ""])
                else:
                    if tier == "top":
                        internal, external = rng.randint(25, 30), rng.randint(55, 69)
                    elif tier == "good":
                        internal, external = rng.randint(21, 27), rng.randint(44, 58)
                    elif tier == "avg":
                        internal, external = rng.randint(16, 23), rng.randint(30, 48)
                    else:
                        internal, external = rng.randint(10, 19), rng.randint(16, 35)
                subj_marks.append((internal, external))

        for (subj_code, _, _), (internal, external) in zip(SUBJECTS, subj_marks):
            exam_status = "ABSENT" if str(external).strip().upper() in ("", "AB", "ABSENT") else "PRESENT"
            marks_rows.append({
                "student_id": sid,
                "subject_code": subj_code,
                "internal_marks": str(internal),
                "external_marks": str(external),
                "exam_status": exam_status,
                "exam_date": "2026-04-20",
            })

    marks_rows.append(dict(marks_rows[25 * 5]))
    marks_rows.append({
        "student_id": "STU050",
        "subject_code": "SUB101",
        "internal_marks": "35",
        "external_marks": "112",
        "exam_status": "PRESENT",
        "exam_date": "2026-04-20",
    })
    marks_rows.append({
        "student_id": "STU061",
        "subject_code": "SUB102",
        "internal_marks": "-4",
        "external_marks": "45",
        "exam_status": "PRESENT",
        "exam_date": "2026-04-20",
    })
    marks_rows.append({
        "student_id": "STU999",
        "subject_code": "SUB101",
        "internal_marks": "20",
        "external_marks": "45",
        "exam_status": "PRESENT",
        "exam_date": "2026-04-20",
    })

    marks_fields = [
        "student_id", "subject_code", "internal_marks",
        "external_marks", "exam_status", "exam_date",
    ]
    with (RAW_DIR / "student_marks_raw.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=marks_fields)
        writer.writeheader()
        writer.writerows(marks_rows)

    att_rows = []
    for s in students:
        sid = s["student_id"]
        if sid in profiles:
            target_att, total_held = profiles[sid]["att"]
            assert total_held == 200
            base = target_att // 20
            rem = target_att % 20
            buckets = [base + (1 if i < rem else 0) for i in range(20)]
            b_idx = 0
            for subj_code, _, _ in SUBJECTS:
                for month in MONTHS:
                    att_rows.append({
                        "student_id": sid,
                        "subject_code": subj_code,
                        "month": month,
                        "classes_held": "10",
                        "classes_attended": str(buckets[b_idx]),
                    })
                    b_idx += 1
        else:
            low_att_student = rng.random() < 0.18
            base_rate = rng.uniform(0.54, 0.73) if low_att_student else rng.uniform(0.76, 0.98)
            for subj_code, _, _ in SUBJECTS:
                for month in MONTHS:
                    held = 10
                    attended = min(held, max(0, round(held * rng.gauss(base_rate, 0.08))))
                    att_rows.append({
                        "student_id": sid,
                        "subject_code": subj_code,
                        "month": month,
                        "classes_held": str(held),
                        "classes_attended": str(attended),
                    })

    att_rows.append(dict(att_rows[40 * 20]))
    att_rows.append({
        "student_id": "STU075",
        "subject_code": "SUB103",
        "month": "2026-04",
        "classes_held": "10",
        "classes_attended": "14",
    })

    att_fields = ["student_id", "subject_code", "month", "classes_held", "classes_attended"]
    with (RAW_DIR / "student_attendance_raw.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=att_fields)
        writer.writeheader()
        writer.writerows(att_rows)

    print(f"Generated raw data in {RAW_DIR}")


if __name__ == "__main__":
    generate()
