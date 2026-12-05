OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/processed/dim_subject.csv'
BADFILE 'output/dim_subject.bad'
INTO TABLE dim_subject
TRUNCATE
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  subject_code,
  subject_name,
  credits,
  max_internal,
  max_external,
  max_total
)
