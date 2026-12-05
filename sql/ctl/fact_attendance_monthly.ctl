OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/processed/fact_attendance_monthly.csv'
BADFILE 'output/fact_attendance_monthly.bad'
INTO TABLE fact_attendance_monthly
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  student_id,
  subject_code,
  month_code,
  classes_held,
  classes_attended,
  attendance_pct
)
