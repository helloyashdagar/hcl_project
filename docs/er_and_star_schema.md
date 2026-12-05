# ER Diagram & Star Schema Design

## 1. Star Schema Diagram

```mermaid
erDiagram
    dim_student ||--|| fact_student_results : "has result"
    dim_student ||--o{ fact_student_marks : "scores in"
    dim_subject ||--o{ fact_student_marks : "evaluated in"
    dim_student ||--o{ fact_attendance_monthly : "attends"
    dim_subject ||--o{ fact_attendance_monthly : "tracked for"

    dim_student {
        varchar2 student_id PK
        varchar2 roll_no UK
        varchar2 student_name
        varchar2 department
        varchar2 section
        number semester
        varchar2 academic_year
        varchar2 email
    }

    dim_subject {
        varchar2 subject_code PK
        varchar2 subject_name
        number credits
        number max_internal
        number max_external
        number max_total
    }

    fact_attendance_monthly {
        varchar2 student_id PK,FK
        varchar2 subject_code PK,FK
        varchar2 month_code PK
        number classes_held
        number classes_attended
        number attendance_pct
    }

    fact_student_marks {
        varchar2 student_id PK,FK
        varchar2 subject_code PK,FK
        number internal_marks
        number external_marks
        number total_marks
        number is_absent
        varchar2 exam_status
        varchar2 subject_status
        varchar2 subject_grade
        date exam_date
        number subj_classes_held
        number subj_classes_attended
        number subj_attendance_pct
    }

    fact_student_results {
        varchar2 student_id PK,FK
        number total_marks
        number max_marks
        number overall_pct
        number total_classes_held
        number total_classes_attended
        number overall_attendance_pct
        varchar2 attendance_status
        number absent_subjects
        number failed_subjects
        varchar2 pass_status
        varchar2 overall_grade
        number grade_point
        number dense_rank
        number standard_rank
        timestamp computed_at
    }
```

## 2. End-to-End Data Flow

```mermaid
flowchart LR
    A["Raw CSVs (student_master, marks_raw, attendance_raw)"] --> B["Python ETL (etl_clean_and_merge.py)"]
    B --> C["Quarantine + Data Quality Report"]
    B --> D["Processed Star Schema CSVs"]
    D --> E["Oracle DB (DDL + Seed / SQL*Loader)"]
    E --> F["PL/SQL sp_compute_student_grades"]
    F --> G["Oracle Views (vw_class_pass_rate, vw_low_attendance_students, vw_class_toppers)"]
    D --> H["Power BI (.pbix) & HTML Dashboard"]
    G --> H
```
