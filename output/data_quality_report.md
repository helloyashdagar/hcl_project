# Data Quality Report — Student Performance & Attendance

## 1. Ingestion & Cleaning Summary

| Dataset | Raw Rows | Clean Rows | Duplicates Removed | Quarantined Rows | Other Fixes |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Student Master | 121 | 120 | 1 | 0 | 4 case/trim, 1 missing emails |
| Subject Marks | 604 | 600 | 1 | 3 | 21 absent marks normalized (`AB`/blank -> `0`, `is_absent=1`) |
| Monthly Attendance | 2402 | 2400 | 1 | 1 | Validated `0 <= attended <= held` |

## 2. Quarantined Records Log

| Source | Reason | Raw Record |
| :--- | :--- | :--- |
| `marks` | `marks_out_of_range` | `{"student_id": "STU050", "subject_code": "SUB101", "internal_marks": "35", "external_marks": "112", "exam_status": "PRESENT", "exam_date": "2026-04-20"}` |
| `marks` | `marks_out_of_range` | `{"student_id": "STU061", "subject_code": "SUB102", "internal_marks": "-4", "external_marks": "45", "exam_status": "PRESENT", "exam_date": "2026-04-20"}` |
| `marks` | `orphan_student_id` | `{"student_id": "STU999", "subject_code": "SUB101", "internal_marks": "20", "external_marks": "45", "exam_status": "PRESENT", "exam_date": "2026-04-20"}` |
| `attendance` | `invalid_attendance_bounds` | `{"student_id": "STU075", "subject_code": "SUB103", "month": "2026-04", "classes_held": "10", "classes_attended": "14"}` |
