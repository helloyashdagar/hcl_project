CREATE OR REPLACE FUNCTION fn_get_letter_grade (
    p_overall_pct IN NUMBER
) RETURN VARCHAR2
IS
BEGIN
    IF p_overall_pct >= 90 THEN
        RETURN 'O';
    ELSIF p_overall_pct >= 80 THEN
        RETURN 'A+';
    ELSIF p_overall_pct >= 70 THEN
        RETURN 'A';
    ELSIF p_overall_pct >= 60 THEN
        RETURN 'B+';
    ELSIF p_overall_pct >= 50 THEN
        RETURN 'B';
    ELSIF p_overall_pct >= 40 THEN
        RETURN 'C';
    ELSE
        RETURN 'F';
    END IF;
END fn_get_letter_grade;
/

CREATE OR REPLACE FUNCTION fn_get_grade_point (
    p_letter_grade IN VARCHAR2
) RETURN NUMBER
IS
BEGIN
    CASE p_letter_grade
        WHEN 'O'  THEN RETURN 10;
        WHEN 'A+' THEN RETURN 9;
        WHEN 'A'  THEN RETURN 8;
        WHEN 'B+' THEN RETURN 7;
        WHEN 'B'  THEN RETURN 6;
        WHEN 'C'  THEN RETURN 5;
        ELSE RETURN 0;
    END CASE;
END fn_get_grade_point;
/

CREATE OR REPLACE PROCEDURE sp_compute_student_grades (
    p_attendance_threshold IN NUMBER DEFAULT 75.00,
    p_subject_pass_marks   IN NUMBER DEFAULT 40
)
IS
    v_processed     NUMBER := 0;
    v_pass_count    NUMBER := 0;
    v_fail_count    NUMBER := 0;
    v_detained_cnt  NUMBER := 0;

    CURSOR c_students IS
        SELECT
            s.student_id,
            NVL(SUM(m.total_marks), 0) AS total_marks,
            COUNT(m.subject_code) * 100 AS max_marks,
            SUM(CASE WHEN m.is_absent = 1 THEN 1 ELSE 0 END) AS absent_subjects,
            SUM(CASE WHEN m.is_absent = 0 AND m.total_marks < p_subject_pass_marks THEN 1 ELSE 0 END) AS failed_subjects,
            NVL(att.total_held, 0) AS total_held,
            NVL(att.total_attended, 0) AS total_attended
        FROM dim_student s
        LEFT JOIN fact_student_marks m
            ON s.student_id = m.student_id
        LEFT JOIN (
            SELECT
                student_id,
                SUM(classes_held) AS total_held,
                SUM(classes_attended) AS total_attended
            FROM fact_attendance_monthly
            GROUP BY student_id
        ) att
            ON s.student_id = att.student_id
        GROUP BY s.student_id, att.total_held, att.total_attended;

    v_overall_pct     NUMBER(5,2);
    v_att_pct         NUMBER(5,2);
    v_att_status      VARCHAR2(20);
    v_pass_status     VARCHAR2(16);
    v_overall_grade   VARCHAR2(4);
    v_grade_point     NUMBER(2);
BEGIN
    DELETE FROM fact_student_results;

    FOR rec IN c_students LOOP
        v_processed := v_processed + 1;

        IF rec.max_marks > 0 THEN
            v_overall_pct := ROUND((rec.total_marks / rec.max_marks) * 100, 2);
        ELSE
            v_overall_pct := 0;
        END IF;

        IF rec.total_held > 0 THEN
            v_att_pct := ROUND((rec.total_attended / rec.total_held) * 100, 2);
        ELSE
            v_att_pct := 0;
        END IF;

        IF v_att_pct < p_attendance_threshold THEN
            v_att_status := 'LOW_ATTENDANCE';
        ELSE
            v_att_status := 'ELIGIBLE';
        END IF;

        IF v_att_pct < p_attendance_threshold THEN
            v_pass_status   := 'DETAINED';
            v_overall_grade := 'DT';
            v_grade_point   := 0;
            v_detained_cnt  := v_detained_cnt + 1;
        ELSIF rec.absent_subjects > 0 THEN
            v_pass_status   := 'FAIL';
            v_overall_grade := 'F';
            v_grade_point   := 0;
            v_fail_count    := v_fail_count + 1;
        ELSIF rec.failed_subjects > 0 THEN
            v_pass_status   := 'FAIL';
            v_overall_grade := 'F';
            v_grade_point   := 0;
            v_fail_count    := v_fail_count + 1;
        ELSE
            v_pass_status   := 'PASS';
            v_overall_grade := fn_get_letter_grade(v_overall_pct);
            v_grade_point   := fn_get_grade_point(v_overall_grade);
            v_pass_count    := v_pass_count + 1;
        END IF;

        INSERT INTO fact_student_results (
            student_id, total_marks, max_marks, overall_pct,
            total_classes_held, total_classes_attended, overall_attendance_pct,
            attendance_status, absent_subjects, failed_subjects,
            pass_status, overall_grade, grade_point,
            dense_rank, standard_rank, computed_at
        ) VALUES (
            rec.student_id, rec.total_marks, rec.max_marks, v_overall_pct,
            rec.total_held, rec.total_attended, v_att_pct,
            v_att_status, rec.absent_subjects, rec.failed_subjects,
            v_pass_status, v_overall_grade, v_grade_point,
            NULL, NULL, SYSTIMESTAMP
        );
    END LOOP;

    MERGE INTO fact_student_results tgt
    USING (
        SELECT
            student_id,
            DENSE_RANK() OVER (ORDER BY total_marks DESC) AS drnk,
            RANK()       OVER (ORDER BY total_marks DESC) AS srnk
        FROM fact_student_results
        WHERE pass_status = 'PASS'
    ) src
    ON (tgt.student_id = src.student_id)
    WHEN MATCHED THEN
        UPDATE SET
            tgt.dense_rank    = src.drnk,
            tgt.standard_rank = src.srnk;

    INSERT INTO grade_audit_log (
        attendance_cutoff, students_processed, pass_count, fail_count, detained_count, notes
    ) VALUES (
        p_attendance_threshold, v_processed, v_pass_count, v_fail_count, v_detained_cnt,
        'Completed sp_compute_student_grades successfully'
    );

    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        INSERT INTO grade_audit_log (
            attendance_cutoff, students_processed, pass_count, fail_count, detained_count, notes
        ) VALUES (
            p_attendance_threshold, v_processed, v_pass_count, v_fail_count, v_detained_cnt,
            'ERROR: ' || SUBSTR(SQLERRM, 1, 350)
        );
        COMMIT;
        RAISE;
END sp_compute_student_grades;
/

BEGIN
    sp_compute_student_grades(p_attendance_threshold => 75.00, p_subject_pass_marks => 40);
END;
/
