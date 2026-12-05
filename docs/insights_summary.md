# Insights Summary — Student Performance & Attendance

## 1. Cohort Overview (`N = 120` Students)
- **Overall Pass Rate:** 62.50% (`75 PASS`, `26 FAIL`, `19 DETAINED`).
- **Low-Attendance Detention Impact:** 19 students (15.83%) fell below the `75.00%` attendance cutoff and were flagged as `DETAINED` (`DT`), including high-scoring cases such as `STU007` (`86.00%` marks, `74.50%` attendance).
- **Absenteeism Impact:** 21 subject exam rows were normalized from `AB` / `absent` / blank to `is_absent = 1`, directly driving exam failures (`STU009`, `STU011`, `STU019`).

## 2. Department-Wise Performance Breakdown

| Department | Students | Pass Rate | Avg Marks % | Avg Attendance % | Detained (<75%) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **CS** | 43 | 67.44% | 72.47% | 82.43% | 9 |
| **IT** | 43 | 60.47% | 59.90% | 84.81% | 4 |
| **ECE** | 34 | 58.82% | 64.25% | 83.50% | 6 |

## 3. Subject-Wise Pass Rate & Absenteeism

| Subject Code | Subject Name | Pass Rate | Absent Count | Avg Marks (/100) |
| :--- | :--- | ---: | ---: | ---: |
| `SUB101` | Data Structures & Algorithms | 89.17% | 6 | 65.38 |
| `SUB102` | Database Management Systems | 89.17% | 5 | 65.92 |
| `SUB103` | Python Programming | 91.67% | 3 | 65.48 |
| `SUB104` | Operating Systems | 91.67% | 4 | 65.64 |
| `SUB105` | Discrete Mathematics | 90.83% | 3 | 65.75 |

## 4. Topper Highlights & Rank Ties
- **Rank #1 (Tie):** `STU001` (Arjun Iyer, `CS-A`) and `STU002` (Ayaan Malhotra, `CS-A`) tied at `465/500` (`93.00%`, Grade `O`).
- **Rank #2:** `STU096` (Kavya Patel, `ECE-B`) scored `456/500` (`91.20%`, Grade `O`).
- **Rank #3:** `STU098` (Tanvi Malhotra, `IT-A`) scored `452/500` (`90.40%`, Grade `O`).
- **Additional Ties:** `STU003` & `STU109` tied at Rank #8 (`440/500`), and `STU004` & `STU005` tied at Rank #12 (`410/500`).

## 5. Recommendations
1. Trigger mentor alerts when student attendance drops below `80%` mid-semester to prevent borderline detentions (`STU007`, `STU021`).
2. Run targeted remedial labs for `IT` in `SUB101` and `SUB102`.
3. Automate follow-up notifications for `AB` exam statuses.
