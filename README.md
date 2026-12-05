# Student Performance and Attendance Dashboard

An end-to-end **HR & Education** data analytics project built with **Python**, **Oracle SQL / PL/SQL**, and **Power BI**.

## Deliverables

| Deliverable | Location | Description |
| :--- | :--- | :--- |
| Problem Statement & KPIs | [`docs/problem_statement_and_kpis.md`](docs/problem_statement_and_kpis.md) | Business rules, grading rubric, 75% detention policy, KPI definitions |
| ER & Star-Schema Diagram | [`docs/er_and_star_schema.md`](docs/er_and_star_schema.md) | Mermaid ER diagram and data flow |
| Raw Data Generator | [`src/generate_raw_data.py`](src/generate_raw_data.py) | Generates 120 students, 604 mark rows, and 2,402 monthly attendance rows |
| Python Cleaning & Merge | [`src/etl_clean_and_merge.py`](src/etl_clean_and_merge.py) | Cleans, deduplicates, quarantines anomalies, merges marks + attendance, computes reference results |
| Jupyter Notebook | [`notebooks/01_data_cleaning_and_eda.ipynb`](notebooks/01_data_cleaning_and_eda.ipynb) | Interactive EDA and pipeline execution notebook |
| Data Quality Report | [`output/data_quality_report.md`](output/data_quality_report.md) | Audit of cleaned rows, duplicates removed, absent normalization, and quarantined records |
| Oracle DDL | [`sql/01_ddl_tables.sql`](sql/01_ddl_tables.sql) | Star schema tables and `grade_audit_log` |
| Oracle Data Load | [`sql/02_load_data.sql`](sql/02_load_data.sql), [`sql/02_seed_all_data.sql`](sql/02_seed_all_data.sql), [`sql/ctl/`](sql/ctl/) | Direct `INSERT` seed script and SQL*Loader control files |
| PL/SQL Grade Procedure | [`sql/03_plsql_grade_procedure.sql`](sql/03_plsql_grade_procedure.sql) | `fn_get_letter_grade`, `fn_get_grade_point`, and `sp_compute_student_grades` |
| Oracle Views & Queries | [`sql/04_views_and_queries.sql`](sql/04_views_and_queries.sql) | `vw_student_results`, `vw_low_attendance_students`, `vw_class_pass_rate`, `vw_subject_pass_rate`, `vw_class_toppers`, `vw_rank_ties` |
| Power BI Specs & DAX | [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax), [`powerbi/POWERBI_BUILD_GUIDE.md`](powerbi/POWERBI_BUILD_GUIDE.md) | DAX measures, relationships, slicers, and drill-down guide |
| Interactive Dashboard | [`dashboard/index.html`](dashboard/index.html) | Browser dashboard with slicers, toppers, low-attendance watchlist, and student scorecard |
| 20-Student Hand-Check | [`docs/hand_check_20_students.md`](docs/hand_check_20_students.md) | Manual verification sheet for `STU001`–`STU020` |
| Automated Test Suite | [`tests/test_grading_and_cases.py`](tests/test_grading_and_cases.py) | Verifies 20/20 hand-check match, absent marks, `<75%` threshold, and rank ties |
| Insights Summary | [`docs/insights_summary.md`](docs/insights_summary.md) | Cohort, department, subject, and topper findings |
| Demo Video Script | [`docs/demo_video_script.md`](docs/demo_video_script.md) | 3–4 minute presentation script |

## Quick Start

```bash
python3 src/generate_raw_data.py
python3 src/etl_clean_and_merge.py
python3 src/build_dashboard_preview.py
python3 -m unittest discover -s tests -v
```

Open `dashboard/index.html` in any web browser to view the interactive dashboard.

## Oracle Database Execution Order

1. `sql/01_ddl_tables.sql`
2. `sql/02_seed_all_data.sql`
3. `sql/03_plsql_grade_procedure.sql`
4. `sql/04_views_and_queries.sql`
5. `sql/05_test_cases.sql`

## Publishing to GitHub

```bash
git init
git add .
git commit -m "Initial commit: Student Performance and Attendance Dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/student-performance-attendance-dashboard.git
git push -u origin main
```
