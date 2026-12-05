BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_rank_ties';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_class_toppers';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_subject_pass_rate';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_class_pass_rate';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_low_attendance_students';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW vw_student_results';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE grade_audit_log CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE fact_student_results CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE fact_student_marks CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE fact_attendance_monthly CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_subject CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE dim_student CASCADE CONSTRAINTS';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/

CREATE TABLE dim_student (
    student_id      VARCHAR2(16)  CONSTRAINT pk_dim_student PRIMARY KEY,
    roll_no         VARCHAR2(24)  NOT NULL CONSTRAINT uq_student_roll UNIQUE,
    student_name    VARCHAR2(100) NOT NULL,
    department      VARCHAR2(16)  NOT NULL,
    section         VARCHAR2(8)   NOT NULL,
    semester        NUMBER(2)     NOT NULL CONSTRAINT chk_semester CHECK (semester BETWEEN 1 AND 8),
    academic_year   VARCHAR2(16)  NOT NULL,
    email           VARCHAR2(120) NOT NULL
);

CREATE INDEX idx_student_dept_sec ON dim_student (department, section);

CREATE TABLE dim_subject (
    subject_code    VARCHAR2(16)  CONSTRAINT pk_dim_subject PRIMARY KEY,
    subject_name    VARCHAR2(100) NOT NULL,
    credits         NUMBER(2)     NOT NULL CONSTRAINT chk_credits CHECK (credits > 0),
    max_internal    NUMBER(3)     DEFAULT 30 NOT NULL,
    max_external    NUMBER(3)     DEFAULT 70 NOT NULL,
    max_total       NUMBER(3)     DEFAULT 100 NOT NULL
);

CREATE TABLE fact_attendance_monthly (
    student_id        VARCHAR2(16) NOT NULL,
    subject_code      VARCHAR2(16) NOT NULL,
    month_code        VARCHAR2(7)  NOT NULL,
    classes_held      NUMBER(4)    NOT NULL CONSTRAINT chk_held_pos CHECK (classes_held > 0),
    classes_attended  NUMBER(4)    NOT NULL CONSTRAINT chk_att_nonneg CHECK (classes_attended >= 0),
    attendance_pct    NUMBER(5,2)  NOT NULL,
    CONSTRAINT pk_fact_att PRIMARY KEY (student_id, subject_code, month_code),
    CONSTRAINT fk_att_student FOREIGN KEY (student_id) REFERENCES dim_student (student_id),
    CONSTRAINT fk_att_subject FOREIGN KEY (subject_code) REFERENCES dim_subject (subject_code),
    CONSTRAINT chk_att_le_held CHECK (classes_attended <= classes_held)
);

CREATE TABLE fact_student_marks (
    student_id             VARCHAR2(16) NOT NULL,
    subject_code           VARCHAR2(16) NOT NULL,
    internal_marks         NUMBER(3)    NOT NULL CONSTRAINT chk_int_range CHECK (internal_marks BETWEEN 0 AND 30),
    external_marks         NUMBER(3)    NOT NULL CONSTRAINT chk_ext_range CHECK (external_marks BETWEEN 0 AND 70),
    total_marks            NUMBER(3)    NOT NULL CONSTRAINT chk_tot_range CHECK (total_marks BETWEEN 0 AND 100),
    is_absent              NUMBER(1)    DEFAULT 0 NOT NULL CONSTRAINT chk_is_absent CHECK (is_absent IN (0, 1)),
    exam_status            VARCHAR2(16) NOT NULL CONSTRAINT chk_exam_status CHECK (exam_status IN ('PRESENT', 'ABSENT')),
    subject_status         VARCHAR2(16) NOT NULL CONSTRAINT chk_subj_status CHECK (subject_status IN ('PASS', 'FAIL', 'ABSENT')),
    subject_grade          VARCHAR2(4)  NOT NULL,
    exam_date              DATE         NOT NULL,
    subj_classes_held      NUMBER(5)    DEFAULT 0 NOT NULL,
    subj_classes_attended  NUMBER(5)    DEFAULT 0 NOT NULL,
    subj_attendance_pct    NUMBER(5,2)  DEFAULT 0 NOT NULL,
    CONSTRAINT pk_fact_marks PRIMARY KEY (student_id, subject_code),
    CONSTRAINT fk_marks_student FOREIGN KEY (student_id) REFERENCES dim_student (student_id),
    CONSTRAINT fk_marks_subject FOREIGN KEY (subject_code) REFERENCES dim_subject (subject_code)
);

CREATE INDEX idx_marks_subject_status ON fact_student_marks (subject_code, subject_status);

CREATE TABLE fact_student_results (
    student_id              VARCHAR2(16) CONSTRAINT pk_fact_results PRIMARY KEY,
    total_marks             NUMBER(5)    NOT NULL,
    max_marks               NUMBER(5)    NOT NULL,
    overall_pct             NUMBER(5,2)  NOT NULL,
    total_classes_held      NUMBER(6)    NOT NULL,
    total_classes_attended  NUMBER(6)    NOT NULL,
    overall_attendance_pct  NUMBER(5,2)  NOT NULL,
    attendance_status       VARCHAR2(20) NOT NULL CONSTRAINT chk_att_stat CHECK (attendance_status IN ('ELIGIBLE', 'LOW_ATTENDANCE')),
    absent_subjects         NUMBER(2)    DEFAULT 0 NOT NULL,
    failed_subjects         NUMBER(2)    DEFAULT 0 NOT NULL,
    pass_status             VARCHAR2(16) NOT NULL CONSTRAINT chk_pass_stat CHECK (pass_status IN ('PASS', 'FAIL', 'DETAINED')),
    overall_grade           VARCHAR2(4)  NOT NULL,
    grade_point             NUMBER(2)    NOT NULL,
    dense_rank              NUMBER(5),
    standard_rank           NUMBER(5),
    computed_at             TIMESTAMP    DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT fk_res_student FOREIGN KEY (student_id) REFERENCES dim_student (student_id)
);

CREATE TABLE grade_audit_log (
    log_id             NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    run_timestamp      TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
    attendance_cutoff  NUMBER(5,2) NOT NULL,
    students_processed NUMBER(6)   NOT NULL,
    pass_count         NUMBER(6)   NOT NULL,
    fail_count         NUMBER(6)   NOT NULL,
    detained_count     NUMBER(6)   NOT NULL,
    notes              VARCHAR2(400)
);
