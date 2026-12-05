# Problem Statement & KPI Definitions

## 1. Problem Statement
Academic departments frequently maintain student marks (internal and external exam sheets) and monthly class attendance in disconnected spreadsheets with inconsistent formatting, duplicate entries, out-of-range scores, and varying representations of exam absenteeism (`AB`, `absent`, blank cells). Because eligibility for university grading depends on meeting a minimum 75.00% attendance threshold, manual grade compilation is slow, error-prone, and delays early intervention for at-risk students.

**Objective:** Build an end-to-end **Python + Oracle PL/SQL + Power BI** analytics pipeline that:
1. Cleans, validates, and merges student master, subject marks, and monthly attendance records.
2. Enforces standardized grading, absenteeism, attendance-detention, and tie-preserving ranking rules inside an Oracle PL/SQL stored procedure.
3. Delivers an interactive Class Results & Attendance Dashboard featuring pass rates, toppers, drill-down by department/section/student, and an automated low-attendance watchlist.

## 2. Business & Grading Rules
- **Subject Assessment:** Each of the 5 core subjects carries `100` max marks (`30` internal + `70` external). Minimum subject passing score is `40/100` with `exam_status = 'PRESENT'`.
- **Absent Marks (`AB`):** Blank, `'AB'`, or `'ABSENT'` external marks are normalized to `is_absent = 1`, `external_marks = 0`, and `subject_status = 'ABSENT'`.
- **Attendance Eligibility:** Minimum overall attendance threshold is `75.00%` (`total_classes_attended / total_classes_held * 100`).
- **Result Precedence:**
  1. `overall_attendance_pct < 75.00` -> `pass_status = 'DETAINED'`, `overall_grade = 'DT'`, `grade_point = 0`.
  2. Else `absent_subjects > 0` -> `pass_status = 'FAIL'`, `overall_grade = 'F'`, `grade_point = 0`.
  3. Else `failed_subjects > 0` -> `pass_status = 'FAIL'`, `overall_grade = 'F'`, `grade_point = 0`.
  4. Else (`PASS`) -> Letter grade by `overall_pct`: `>=90` (`O`, 10), `>=80` (`A+`, 9), `>=70` (`A`, 8), `>=60` (`B+`, 7), `>=50` (`B`, 6), `>=40` (`C`, 5).
- **Ranking Rule:** Computed only over `PASS` students ordered by `total_marks DESC`, preserving ties via both `DENSE_RANK()` and `RANK()`.

## 3. KPI Definitions

| KPI Name | Formula | Grain | Target / Alert |
| :--- | :--- | :--- | :--- |
| Class Pass Rate (%) | `(COUNT(PASS) / COUNT(Total Students)) * 100` | Dept / Section / Overall | Target >= `75%` |
| Overall Attendance (%) | `(SUM(classes_attended) / SUM(classes_held)) * 100` | Student / Subject / Month | Minimum `75.00%` |
| Low-Attendance Count | `COUNT(overall_attendance_pct < 75.00)` | Cohort | Alert > `0` |
| Subject Pass Rate (%) | `(COUNT(subject_status = 'PASS') / COUNT(enrolled)) * 100` | Subject | Target >= `85%` |
| Absenteeism Count | `COUNT(is_absent = 1)` | Subject / Student | Track per exam |
| Average Score (%) | `AVG(overall_pct)` | Dept / Section / Overall | Benchmark `70%` |
| Class Topper Rank | `DENSE_RANK() OVER (ORDER BY total_marks DESC)` for `PASS` | Student | Top 10 displayed |
