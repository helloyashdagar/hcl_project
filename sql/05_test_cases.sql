SELECT
    r.student_id,
    s.student_name,
    r.absent_subjects,
    r.overall_attendance_pct,
    r.pass_status,
    r.overall_grade
FROM fact_student_results r
JOIN dim_student s ON s.student_id = r.student_id
WHERE r.absent_subjects > 0
ORDER BY r.student_id;

SELECT
    student_id,
    student_name,
    overall_attendance_pct,
    attendance_status,
    pass_status,
    overall_grade
FROM vw_student_results
WHERE student_id IN ('STU006', 'STU007', 'STU008', 'STU010', 'STU020')
ORDER BY student_id;

SELECT * FROM vw_rank_ties;

SELECT
    student_id,
    total_marks,
    overall_pct,
    overall_attendance_pct,
    absent_subjects,
    failed_subjects,
    pass_status,
    overall_grade,
    dense_rank,
    standard_rank
FROM vw_student_results
WHERE student_id BETWEEN 'STU001' AND 'STU020'
ORDER BY student_id;

SELECT * FROM grade_audit_log ORDER BY log_id DESC;
