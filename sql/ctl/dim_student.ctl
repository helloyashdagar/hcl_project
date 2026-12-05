OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/processed/dim_student.csv'
BADFILE 'output/dim_student.bad'
INTO TABLE dim_student
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  student_id,
  roll_no,
  student_name,
  department,
  section,
  semester,
  academic_year,
  email
)
