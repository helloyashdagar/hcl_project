CREATE OR REPLACE VIEW vw_student_results AS
SELECT
    s.student_id,
    s.roll_no,
    s.student_name,
    s.department,
    s.section,
    s.semester,
    s.academic_year,
    r.total_marks,
    r.max_marks,
    r.overall_pct,
    r.total_classes_held,
    r.total_classes_attended,
    r.overall_attendance_pct,
    r.attendance_status,
    r.absent_subjects,
    r.failed_subjects,
    r.pass_status,
    r.overall_grade,
    r.grade_point,
    r.dense_rank,
    r.standard_rank
FROM dim_student s
JOIN fact_student_results r
  ON s.student_id = r.student_id;

CREATE OR REPLACE VIEW vw_low_attendance_students AS
SELECT
    s.student_id,
    s.roll_no,
    s.student_name,
    s.department,
    s.section,
    r.total_classes_held,
    r.total_classes_attended,
    r.overall_attendance_pct,
    ROUND(75.00 - r.overall_attendance_pct, 2) AS attendance_shortfall_pct,
    r.total_marks,
    r.overall_pct,
    r.pass_status,
    r.overall_grade
FROM dim_student s
JOIN fact_student_results r
  ON s.student_id = r.student_id
WHERE r.overall_attendance_pct < 75.00
ORDER BY r.overall_attendance_pct ASC, s.student_id ASC;

CREATE OR REPLACE VIEW vw_class_pass_rate AS
SELECT
    s.department,
    s.section,
    COUNT(*) AS total_students,
    SUM(CASE WHEN r.pass_status = 'PASS' THEN 1 ELSE 0 END) AS passed_students,
    SUM(CASE WHEN r.pass_status = 'FAIL' THEN 1 ELSE 0 END) AS failed_students,
    SUM(CASE WHEN r.pass_status = 'DETAINED' THEN 1 ELSE 0 END) AS detained_students,
    ROUND(SUM(CASE WHEN r.pass_status = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS pass_rate_pct,
    ROUND(AVG(r.overall_pct), 2) AS avg_marks_pct,
    ROUND(AVG(r.overall_attendance_pct), 2) AS avg_attendance_pct
FROM dim_student s
JOIN fact_student_results r
  ON s.student_id = r.student_id
GROUP BY s.department, s.section;

CREATE OR REPLACE VIEW vw_subject_pass_rate AS
SELECT
    sub.subject_code,
    sub.subject_name,
    COUNT(*) AS total_appeared_or_enrolled,
    SUM(CASE WHEN m.subject_status = 'PASS' THEN 1 ELSE 0 END) AS pass_count,
    SUM(CASE WHEN m.subject_status = 'FAIL' THEN 1 ELSE 0 END) AS fail_count,
    SUM(CASE WHEN m.is_absent = 1 THEN 1 ELSE 0 END) AS absent_count,
    ROUND(SUM(CASE WHEN m.subject_status = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS subject_pass_rate_pct,
    ROUND(AVG(m.total_marks), 2) AS avg_subject_marks,
    ROUND(AVG(m.subj_attendance_pct), 2) AS avg_subject_attendance_pct
FROM dim_subject sub
JOIN fact_student_marks m
  ON sub.subject_code = m.subject_code
GROUP BY sub.subject_code, sub.subject_name;

CREATE OR REPLACE VIEW vw_class_toppers AS
SELECT
    r.dense_rank,
    r.standard_rank,
    s.student_id,
    s.roll_no,
    s.student_name,
    s.department,
    s.section,
    r.total_marks,
    r.overall_pct,
    r.overall_attendance_pct,
    r.overall_grade
FROM dim_student s
JOIN fact_student_results r
  ON s.student_id = r.student_id
WHERE r.pass_status = 'PASS'
  AND r.dense_rank <= 10
ORDER BY r.dense_rank ASC, s.student_id ASC;

CREATE OR REPLACE VIEW vw_rank_ties AS
SELECT
    r.dense_rank,
    r.standard_rank,
    r.total_marks,
    COUNT(*) AS tied_student_count,
    LISTAGG(s.student_id || ' (' || s.student_name || ')', ', ')
        WITHIN GROUP (ORDER BY s.student_id) AS tied_students
FROM dim_student s
JOIN fact_student_results r
  ON s.student_id = r.student_id
WHERE r.pass_status = 'PASS'
GROUP BY r.dense_rank, r.standard_rank, r.total_marks
HAVING COUNT(*) > 1
ORDER BY r.dense_rank ASC;

SELECT overall_grade, pass_status, COUNT(*) AS student_count,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM vw_student_results
GROUP BY overall_grade, pass_status
ORDER BY student_count DESC;

SELECT *
FROM (
    SELECT
        department,
        student_id,
        student_name,
        total_marks,
        overall_pct,
        DENSE_RANK() OVER (PARTITION BY department ORDER BY total_marks DESC) AS dept_rank
    FROM vw_student_results
    WHERE pass_status = 'PASS'
)
WHERE dept_rank <= 3
ORDER BY department, dept_rank, student_id;

SELECT
    CASE
        WHEN overall_attendance_pct < 75 THEN '1. Below 75% (Detained)'
        WHEN overall_attendance_pct < 85 THEN '2. 75% - 84.99%'
        ELSE '3. 85% and Above'
    END AS attendance_band,
    COUNT(*) AS students,
    ROUND(AVG(overall_pct), 2) AS avg_score_pct,
    ROUND(SUM(CASE WHEN pass_status = 'PASS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS pass_rate_pct
FROM vw_student_results
GROUP BY
    CASE
        WHEN overall_attendance_pct < 75 THEN '1. Below 75% (Detained)'
        WHEN overall_attendance_pct < 85 THEN '2. 75% - 84.99%'
        ELSE '3. 85% and Above'
    END
ORDER BY attendance_band;
