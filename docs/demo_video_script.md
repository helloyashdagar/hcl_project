# Demo Video Walkthrough Script

1. **0:00 – 0:35 | Problem Statement & Schema:** Open `README.md` and `docs/er_and_star_schema.md` to explain the data model and 75% attendance rule.
2. **0:35 – 1:25 | Python ETL & Data Quality:** Run `python3 src/etl_clean_and_merge.py` and open `output/data_quality_report.md` showing `4` quarantined rows, `3` duplicates removed, and `21` normalized absent entries.
3. **1:25 – 2:15 | Oracle PL/SQL & Views:** Walk through `sql/03_plsql_grade_procedure.sql` (`sp_compute_student_grades`) and `sql/04_views_and_queries.sql`.
4. **2:15 – 3:10 | Interactive Dashboard:** Open `dashboard/index.html` (or `.pbix`), filter by Department/Section/Status, show Class Toppers with rank ties, Low-Attendance Watchlist, and click a student row for the scorecard.
5. **3:10 – 3:40 | Automated Verification:** Run `python3 -m unittest discover -s tests -v` to confirm all 6 test cases pass.
