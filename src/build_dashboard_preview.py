from __future__ import annotations

import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DASHBOARD_DIR = BASE_DIR / "dashboard"


def load_csv(name: str) -> list[dict[str, str]]:
    with (PROCESSED_DIR / name).open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_html() -> None:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    results = load_csv("fact_student_results.csv")
    marks = load_csv("fact_student_marks.csv")
    subjects = {s["subject_code"]: s["subject_name"] for s in load_csv("dim_subject.csv")}

    payload = {
        "results": [
            {
                "student_id": r["student_id"],
                "roll_no": r["roll_no"],
                "student_name": r["student_name"],
                "department": r["department"],
                "section": r["section"],
                "total_marks": int(r["total_marks"]),
                "max_marks": int(r["max_marks"]),
                "overall_pct": float(r["overall_pct"]),
                "classes_held": int(r["total_classes_held"]),
                "classes_attended": int(r["total_classes_attended"]),
                "attendance_pct": float(r["overall_attendance_pct"]),
                "attendance_status": r["attendance_status"],
                "absent_subjects": int(r["absent_subjects"]),
                "failed_subjects": int(r["failed_subjects"]),
                "pass_status": r["pass_status"],
                "overall_grade": r["overall_grade"],
                "dense_rank": int(r["dense_rank"]) if r["dense_rank"] else None,
                "standard_rank": int(r["standard_rank"]) if r["standard_rank"] else None,
            }
            for r in results
        ],
        "marks": [
            {
                "student_id": m["student_id"],
                "subject_code": m["subject_code"],
                "subject_name": subjects.get(m["subject_code"], m["subject_code"]),
                "internal_marks": int(m["internal_marks"]),
                "external_marks": int(m["external_marks"]),
                "total_marks": int(m["total_marks"]),
                "is_absent": int(m["is_absent"]),
                "subject_status": m["subject_status"],
                "subject_grade": m["subject_grade"],
                "subj_attendance_pct": float(m["subj_attendance_pct"]),
            }
            for m in marks
        ],
        "subjects": subjects,
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Student Performance &amp; Attendance Dashboard</title>
<style>
  :root {{
    --bg: #f1f5f9; --card: #ffffff; --card2: #f8fafc; --text: #0f172a;
    --muted: #64748b; --accent: #2563eb; --green: #16a34a; --amber: #d97706;
    --red: #dc2626; --border: #e2e8f0;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); }}
  header {{ padding: 20px 28px; border-bottom: 1px solid var(--border); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; background: var(--card); }}
  header h1 {{ margin: 0; font-size: 20px; font-weight: 700; color: var(--text); }}
  header p {{ margin: 4px 0 0; color: var(--muted); font-size: 13px; }}
  .filters {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  select, button {{ background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 8px 12px; border-radius: 8px; font-size: 13px; cursor: pointer; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04); }}
  button:hover, select:hover {{ border-color: var(--accent); }}
  main {{ padding: 24px 28px; max-width: 1400px; margin: 0 auto; display: grid; gap: 20px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 14px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05); }}
  .kpi .label {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; font-weight: 600; }}
  .kpi .value {{ font-size: 28px; font-weight: 700; margin-top: 6px; color: var(--text); }}
  .kpi .sub {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 20px; }}
  .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05); }}
  .panel h2 {{ margin: 0 0 14px; font-size: 15px; display: flex; justify-content: space-between; align-items: center; color: var(--text); }}
  .panel h2 span {{ font-size: 12px; color: var(--muted); font-weight: 400; }}
  .bar-row {{ margin-bottom: 12px; }}
  .bar-meta {{ display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 4px; color: var(--text); }}
  .bar-track {{ height: 10px; background: #e2e8f0; border-radius: 999px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 999px; transition: width 0.25s ease; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 9px 10px; text-align: left; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; background: var(--card2); position: sticky; top: 0; }}
  tr.clickable:hover {{ background: var(--card2); cursor: pointer; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; }}
  .PASS {{ background: #dcfce7; color: #15803d; }}
  .FAIL {{ background: #fef3c7; color: #b45309; }}
  .DETAINED {{ background: #fee2e2; color: #b91c1c; }}
  .TIE {{ background: #dbeafe; color: #1d4ed8; margin-left: 4px; }}
  .modal-bg {{ position: fixed; inset: 0; background: rgba(15, 23, 42, 0.45); display: none; align-items: center; justify-content: center; padding: 20px; z-index: 50; }}
  .modal {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; max-width: 720px; width: 100%; padding: 22px; box-shadow: 0 20px 25px -5px rgba(15, 23, 42, 0.15); }}
  .modal-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
  .scroll-table {{ max-height: 360px; overflow-y: auto; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Student Performance &amp; Attendance Dashboard</h1>
    <p>Class Results, Toppers, Rank Ties &amp; Low-Attendance Watchlist (&lt;75%)</p>
  </div>
  <div class="filters">
    <select id="deptFilter"><option value="ALL">All Departments</option></select>
    <select id="secFilter"><option value="ALL">All Sections</option><option value="A">Section A</option><option value="B">Section B</option></select>
    <select id="statusFilter"><option value="ALL">All Statuses</option><option value="PASS">PASS</option><option value="FAIL">FAIL</option><option value="DETAINED">DETAINED (&lt;75% Att.)</option></select>
    <button id="resetBtn">Reset Filters</button>
  </div>
</header>

<main>
  <section class="kpis" id="kpiRow"></section>

  <section class="grid-2">
    <div class="panel">
      <h2>Pass Rate &amp; Avg Score by Department / Section <span id="drillHint">Filtered view</span></h2>
      <div id="deptChart"></div>
    </div>
    <div class="panel">
      <h2>Subject-Wise Pass Rate &amp; Absenteeism <span>All 5 core subjects</span></h2>
      <div id="subjectChart"></div>
    </div>
  </section>

  <section class="grid-2">
    <div class="panel">
      <h2>Class Toppers (Dense Rank &le; 10) <span>Click any student for scorecard</span></h2>
      <div class="scroll-table">
        <table>
          <thead><tr><th>Rank</th><th>Student</th><th>Dept</th><th>Marks</th><th>Score %</th><th>Att %</th><th>Grade</th></tr></thead>
          <tbody id="toppersBody"></tbody>
        </table>
      </div>
    </div>
    <div class="panel">
      <h2>Low-Attendance Watchlist (&lt; 75.00%) <span>Detained / Ineligible alert list</span></h2>
      <div class="scroll-table">
        <table>
          <thead><tr><th>ID</th><th>Student</th><th>Dept</th><th>Attended</th><th>Att %</th><th>Shortfall</th><th>Status</th></tr></thead>
          <tbody id="lowAttBody"></tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<div class="modal-bg" id="modalBg">
  <div class="modal">
    <div class="modal-head">
      <div>
        <h2 id="modalTitle" style="margin:0">Student Scorecard</h2>
        <div id="modalSub" style="color:var(--muted);font-size:13px;margin-top:4px"></div>
      </div>
      <button onclick="closeModal()">Close</button>
    </div>
    <table>
      <thead><tr><th>Code</th><th>Subject</th><th>Internal (30)</th><th>External (70)</th><th>Total (100)</th><th>Att %</th><th>Status</th><th>Grade</th></tr></thead>
      <tbody id="modalMarksBody"></tbody>
    </table>
  </div>
</div>

<script>
const DATA = {json.dumps(payload)};
const deptSel = document.getElementById("deptFilter");
const secSel = document.getElementById("secFilter");
const statusSel = document.getElementById("statusFilter");

[...new Set(DATA.results.map(r => r.department))].sort().forEach(d => {{
  const opt = document.createElement("option");
  opt.value = d; opt.textContent = "Dept: " + d;
  deptSel.appendChild(opt);
}});

function getFiltered() {{
  return DATA.results.filter(r =>
    (deptSel.value === "ALL" || r.department === deptSel.value) &&
    (secSel.value === "ALL" || r.section === secSel.value) &&
    (statusSel.value === "ALL" || r.pass_status === statusSel.value)
  );
}}

function openStudent(sid) {{
  const stu = DATA.results.find(r => r.student_id === sid);
  const subjs = DATA.marks.filter(m => m.student_id === sid);
  document.getElementById("modalTitle").textContent = `${{stu.student_name}} (${{stu.student_id}})`;
  document.getElementById("modalSub").textContent =
    `${{stu.department}}-${{stu.section}} | Roll: ${{stu.roll_no}} | Total: ${{stu.total_marks}}/${{stu.max_marks}} (${{stu.overall_pct}}%) | Attendance: ${{stu.attendance_pct}}% | Status: ${{stu.pass_status}} (${{stu.overall_grade}})`;
  document.getElementById("modalMarksBody").innerHTML = subjs.map(m => `
    <tr>
      <td>${{m.subject_code}}</td>
      <td>${{m.subject_name}}</td>
      <td>${{m.internal_marks}}</td>
      <td>${{m.is_absent ? "AB (0)" : m.external_marks}}</td>
      <td><strong>${{m.total_marks}}</strong></td>
      <td>${{m.subj_attendance_pct.toFixed(1)}}%</td>
      <td><span class="badge ${{m.subject_status === 'PASS' ? 'PASS' : (m.subject_status === 'ABSENT' ? 'DETAINED' : 'FAIL')}}">${{m.subject_status}}</span></td>
      <td><strong>${{m.subject_grade}}</strong></td>
    </tr>
  `).join("");
  document.getElementById("modalBg").style.display = "flex";
}}

function closeModal() {{ document.getElementById("modalBg").style.display = "none"; }}
document.getElementById("modalBg").addEventListener("click", e => {{ if (e.target.id === "modalBg") closeModal(); }});

function render() {{
  const rows = getFiltered();
  const n = rows.length || 1;
  const passed = rows.filter(r => r.pass_status === "PASS").length;
  const lowAtt = rows.filter(r => r.attendance_pct < 75).length;
  const avgScore = rows.reduce((a, b) => a + b.overall_pct, 0) / n;
  const totalHeld = rows.reduce((a, b) => a + b.classes_held, 0);
  const totalAtt = rows.reduce((a, b) => a + b.classes_attended, 0);
  const avgAtt = totalHeld ? (totalAtt * 100 / totalHeld) : 0;

  document.getElementById("kpiRow").innerHTML = `
    <div class="kpi"><div class="label">Total Students</div><div class="value">${{rows.length}}</div><div class="sub">Active filtered cohort</div></div>
    <div class="kpi"><div class="label">Class Pass Rate</div><div class="value" style="color:var(--green)">${{(passed*100/n).toFixed(1)}}%</div><div class="sub">${{passed}} passed</div></div>
    <div class="kpi"><div class="label">Avg Score</div><div class="value" style="color:var(--accent)">${{avgScore.toFixed(1)}}%</div><div class="sub">Out of 500 marks</div></div>
    <div class="kpi"><div class="label">Avg Attendance</div><div class="value">${{avgAtt.toFixed(1)}}%</div><div class="sub">${{totalAtt}} / ${{totalHeld}} classes</div></div>
    <div class="kpi"><div class="label">Low Attendance (&lt;75%)</div><div class="value" style="color:var(--red)">${{lowAtt}}</div><div class="sub">Detained / watchlist</div></div>
  `;

  const groups = {{}};
  rows.forEach(r => {{
    const key = `${{r.department}} - Sec ${{r.section}}`;
    if (!groups[key]) groups[key] = {{ total: 0, pass: 0, pctSum: 0 }};
    groups[key].total++;
    if (r.pass_status === "PASS") groups[key].pass++;
    groups[key].pctSum += r.overall_pct;
  }});
  document.getElementById("deptChart").innerHTML = Object.keys(groups).sort().map(k => {{
    const g = groups[k];
    const pr = (g.pass * 100 / g.total).toFixed(1);
    const av = (g.pctSum / g.total).toFixed(1);
    return `<div class="bar-row">
      <div class="bar-meta"><span><strong>${{k}}</strong> (${{g.total}} students)</span><span>Pass: ${{pr}}% | Avg: ${{av}}%</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${{pr}}%;background:var(--green)"></div></div>
    </div>`;
  }}).join("") || "<p style='color:var(--muted)'>No records match filter.</p>";

  const ids = new Set(rows.map(r => r.student_id));
  const subjMap = {{}};
  DATA.marks.filter(m => ids.has(m.student_id)).forEach(m => {{
    if (!subjMap[m.subject_code]) subjMap[m.subject_code] = {{ name: m.subject_name, total: 0, pass: 0, abs: 0 }};
    subjMap[m.subject_code].total++;
    if (m.subject_status === "PASS") subjMap[m.subject_code].pass++;
    if (m.is_absent === 1) subjMap[m.subject_code].abs++;
  }});
  document.getElementById("subjectChart").innerHTML = Object.keys(subjMap).sort().map(code => {{
    const s = subjMap[code];
    const pr = s.total ? (s.pass * 100 / s.total).toFixed(1) : "0.0";
    return `<div class="bar-row">
      <div class="bar-meta"><span><strong>${{code}}</strong> ${{s.name}}</span><span>Pass: ${{pr}}% | Absent: ${{s.abs}}</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${{pr}}%;background:var(--accent)"></div></div>
    </div>`;
  }}).join("") || "<p style='color:var(--muted)'>No records match filter.</p>";

  const toppers = rows.filter(r => r.pass_status === "PASS" && r.dense_rank <= 10)
    .sort((a, b) => a.dense_rank - b.dense_rank || a.student_id.localeCompare(b.student_id));
  const rankCounts = {{}};
  toppers.forEach(t => rankCounts[t.dense_rank] = (rankCounts[t.dense_rank] || 0) + 1);
  document.getElementById("toppersBody").innerHTML = toppers.map(t => `
    <tr class="clickable" onclick="openStudent('${{t.student_id}}')">
      <td><strong>#${{t.dense_rank}}</strong>${{rankCounts[t.dense_rank] > 1 ? '<span class="badge TIE">TIE</span>' : ''}}</td>
      <td>${{t.student_name}} <span style="color:var(--muted)">(${{t.student_id}})</span></td>
      <td>${{t.department}}-${{t.section}}</td>
      <td>${{t.total_marks}}/500</td>
      <td>${{t.overall_pct.toFixed(1)}}%</td>
      <td>${{t.attendance_pct.toFixed(1)}}%</td>
      <td><span class="badge PASS">${{t.overall_grade}}</span></td>
    </tr>
  `).join("") || "<tr><td colspan='7' style='color:var(--muted)'>No toppers in current filter.</td></tr>";

  const lowList = rows.filter(r => r.attendance_pct < 75)
    .sort((a, b) => a.attendance_pct - b.attendance_pct || a.student_id.localeCompare(b.student_id));
  document.getElementById("lowAttBody").innerHTML = lowList.map(l => `
    <tr class="clickable" onclick="openStudent('${{l.student_id}}')">
      <td>${{l.student_id}}</td>
      <td>${{l.student_name}}</td>
      <td>${{l.department}}-${{l.section}}</td>
      <td>${{l.classes_attended}}/${{l.classes_held}}</td>
      <td style="color:var(--red)"><strong>${{l.attendance_pct.toFixed(1)}}%</strong></td>
      <td>-${{(75 - l.attendance_pct).toFixed(1)}}%</td>
      <td><span class="badge DETAINED">${{l.pass_status}}</span></td>
    </tr>
  `).join("") || "<tr><td colspan='7' style='color:var(--muted)'>No low-attendance students in current filter.</td></tr>";
}}

[deptSel, secSel, statusSel].forEach(el => el.addEventListener("change", render));
document.getElementById("resetBtn").addEventListener("click", () => {{
  deptSel.value = "ALL"; secSel.value = "ALL"; statusSel.value = "ALL"; render();
}});
render();
</script>
</body>
</html>
"""
    out_file = DASHBOARD_DIR / "index.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Generated {out_file}")


if __name__ == "__main__":
    build_html()
