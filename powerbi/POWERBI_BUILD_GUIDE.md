# Power BI Dashboard Build Guide (`.pbix`)

Build the `.pbix` report in Power BI Desktop using the cleaned star-schema CSVs in `data/processed/` (or Oracle views `vw_*`) and the DAX formulas in `powerbi/dax_measures.dax`. For browser preview on macOS, open `dashboard/index.html`.

## 1. Star Schema Relationships

| Relationship | From (Many) | To (One) | Cardinality | Cross-Filter |
| :--- | :--- | :--- | :--- | :--- |
| Student -> Results | `fact_student_results[student_id]` | `dim_student[student_id]` | `1:1` | Single (`dim_student` -> `fact_student_results`) |
| Student -> Marks | `fact_student_marks[student_id]` | `dim_student[student_id]` | `*:1` | Single |
| Subject -> Marks | `fact_student_marks[subject_code]` | `dim_subject[subject_code]` | `*:1` | Single |
| Student -> Monthly Att | `fact_attendance_monthly[student_id]` | `dim_student[student_id]` | `*:1` | Single |
| Subject -> Monthly Att | `fact_attendance_monthly[subject_code]` | `dim_subject[subject_code]` | `*:1` | Single |

## 2. Drill-Down Hierarchies

- **Academic Hierarchy** (in `dim_student`): `department` -> `section` -> `student_name`
- **Subject Hierarchy**: `dim_subject[subject_name]` -> `dim_student[department]` -> `dim_student[student_name]`

## 3. Report Pages

### Page 1: Executive Class Results & Pass Rate Overview
- **Slicers:** `dim_student[department]`, `dim_student[section]`, `fact_student_results[pass_status]`, `fact_student_results[overall_grade]`
- **KPI Cards:** `Total Students`, `Class Pass Rate %`, `Average Score %`, `Average Attendance %`, `Low Attendance Count (<75%)`
- **Clustered Column Chart:** Axis `Academic Hierarchy`, Values `Class Pass Rate %`, `Average Score %`
- **Donut Chart:** Legend `fact_student_results[overall_grade]`, Values `Total Students`
- **Stacked Bar Chart:** Y-Axis `dim_subject[subject_name]`, X-Axis `Subject Pass Rate %`

### Page 2: Class Toppers & Rank Tie Analysis
- **Table (`Class Toppers`):** `dense_rank`, `standard_rank`, `student_id`, `student_name`, `department`, `section`, `total_marks`, `overall_pct`, `overall_attendance_pct`, `overall_grade` filtered to `pass_status = "PASS"` and `dense_rank <= 10`
- **Scatter Plot:** X-Axis `overall_attendance_pct` (reference line at `75%`), Y-Axis `overall_pct` (reference line at `40%`), Legend `pass_status`

### Page 3: Low-Attendance Watchlist & Monthly Trend
- **Table (`Low-Attendance Watchlist < 75%`):** `student_id`, `roll_no`, `student_name`, `department`, `section`, `total_classes_attended`, `total_classes_held`, `overall_attendance_pct`, `Attendance Shortfall %`, `pass_status` filtered to `overall_attendance_pct < 75`
- **Line Chart:** X-Axis `fact_attendance_monthly[month]`, Y-Axis `Monthly Attendance %`, Legend `dim_student[department]`

### Drill-Through Page: Student Scorecard
- Drill-through filter on `dim_student[student_id]` showing overall attendance gauge and subject-wise marks table from `fact_student_marks`.
