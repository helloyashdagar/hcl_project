OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/processed/fact_student_marks.csv'
BADFILE 'output/fact_student_marks.bad'
INTO TABLE fact_student_marks
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  student_id,
  subject_code,
  internal_marks,
  external_marks,
  total_marks,
  is_absent,
  exam_status,
  subject_status,
  subject_grade,
  exam_date DATE "YYYY-MM-DD",
  subj_classes_held,
  subj_classes_attended,
  subj_attendance_pct
)
