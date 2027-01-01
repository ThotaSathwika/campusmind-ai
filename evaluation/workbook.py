from pathlib import Path
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule


def style(ws, widths):
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="17354C")
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[1].height = 32
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.row % 2 == 0:
                c.fill = PatternFill("solid", fgColor="EEF5F6")


def export(runs=None, dest=Path("reports/AI_Evaluation.xlsx")):
    questions = json.loads((Path(__file__).parent / "questions.json").read_text())
    w = Workbook()
    s = w.active
    s.title = "Comparison"
    s.append(["Metric", "Baseline • dense", "Experiment • hybrid", "Interpretation"])
    for label, f, desc in [
        (
            "Accuracy",
            lambda sh: f'=IF(COUNT({sh}!L2:L26)=25,AVERAGE({sh}!L2:L26),"Pending")',
            "Fully correct including correct refusals / 25",
        ),
        (
            "Average response (s)",
            lambda sh: f'=IF(COUNT({sh}!H2:H26)=25,AVERAGE({sh}!H2:H26),"Pending")',
            "End-to-end retrieval + generation including model reloads, excluding indexing",
        ),
        (
            "Peak host RAM (MiB)",
            lambda sh: f'=IF(COUNT({sh}!I2:I26)=25,MAX({sh}!I2:I26),"Pending")',
            "Maximum host-used physical RAM, includes OS/other processes; excludes GPU VRAM",
        ),
        (
            "Mean peak RAM increase (MiB)",
            lambda sh: f'=IF(COUNT({sh}!J2:J26)=25,AVERAGE({sh}!J2:J26),"Pending")',
            "Per-query increment over initial host RAM",
        ),
        (
            "Hallucination rate",
            lambda sh: f'=IF(COUNT({sh}!M2:M26)=25,AVERAGE({sh}!M2:M26),"Pending")',
            "Raw model response unsupported factual claim / 25 (even if guard withheld it)",
        ),
        (
            "Citation correctness",
            lambda sh: f'=IF(COUNT({sh}!N2:N21)=20,AVERAGE({sh}!N2:N21),"Pending")',
            "Correct source support / 20 answerable questions; refusals score 0",
        ),
        (
            "Unanswerable refusal accuracy",
            lambda sh: f'=IF(COUNT({sh}!L22:L26)=5,AVERAGE({sh}!L22:L26),"Pending")',
            "Correct refusals / 5",
        ),
        (
            "Easy accuracy",
            lambda sh: f'=IF(COUNT({sh}!L2:L11)=10,AVERAGE({sh}!L2:L11),"Pending")',
            "Correct / 10",
        ),
        (
            "Hard accuracy",
            lambda sh: f'=IF(COUNT({sh}!L12:L21)=10,AVERAGE({sh}!L12:L21),"Pending")',
            "Correct / 10",
        ),
    ]:
        s.append([label, f("Dense"), f("Hybrid"), desc])
    for row in [2, 6, 7, 8, 9, 10]:
        for col in ("B", "C"):
            s[f"{col}{row}"].number_format = "0.0%"
    style(s, [31, 23, 23, 86])
    for r in range(2, 11):
        s.row_dimensions[r].height = 42
    for mode in ("dense", "hybrid"):
        ws = w.create_sheet(mode.title())
        ws.append(
            [
                "ID",
                "Difficulty",
                "Question",
                "Expected answer",
                "Gold PDF pages",
                "Displayed answer",
                "Raw model output",
                "Latency s",
                "Peak host RAM MiB",
                "Peak increase MiB",
                "Cited pages + status",
                "Accuracy 0/1",
                "Hallucination 0/1",
                "Citation correct 0/1",
                "Reviewer reasoning",
                "Retrieved pages",
            ]
        )
        data = {}
        if runs and (runs / (mode + ".json")).exists():
            data = json.loads((runs / (mode + ".json")).read_text())
        for q in questions:
            r = data.get(q["id"], {})
            pages = ", ".join(str(c["page"]) for c in r.get("cited", []))
            retrieved = ", ".join(str(c["page"]) for c in r.get("retrieved", []))
            ws.append(
                [
                    q["id"],
                    q["difficulty"],
                    q["question"],
                    q["gold"],
                    ", ".join(map(str, q["pages"])) or "N/A",
                    r.get("answer"),
                    r.get("raw_answer", r.get("error")),
                    r.get("seconds"),
                    r.get("host_peak_mib"),
                    r.get("host_delta_mib"),
                    (pages + " | " + r["status"]) if r else "NOT RUN",
                    None,
                    None,
                    None,
                    None,
                    retrieved,
                ]
            )
        # Model responses and questions are data, not spreadsheet formulas.
        # Preserve their literal text, even when a response starts with '='.
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
        style(ws, [10, 18, 55, 55, 16, 65, 65, 13, 17, 17, 30, 15, 15, 15, 45, 18])
        for i in range(2, 27):
            ws.row_dimensions[i].height = 80
        dv = DataValidation(type="list", formula1='"0,1"', allow_blank=True)
        dv.error = "Enter 0 or 1"
        dv.showErrorMessage = True
        ws.add_data_validation(dv)
        dv.add("L2:N26")
        for row in ws.iter_rows(min_row=2, min_col=12, max_col=15):
            for c in row:
                c.fill = PatternFill("solid", fgColor="FFF2CC")
    f = w.create_sheet("Worst failures")
    f.append(
        [
            "Priority",
            "Question ID",
            "Configuration",
            "Observed error / evidence",
            "Root cause",
            "Next fix",
            "Retest criterion",
        ]
    )
    for i in range(1, 4):
        f.append([i, None, None, "Not evaluated", None, None, None])
    style(f, [12, 15, 20, 55, 36, 48, 40])
    for i in range(2, 5):
        f.row_dimensions[i].height = 60
    m = w.create_sheet("Protocol")
    m.append(["Item", "Instructions / value"])
    items = [
        (
            "Status",
            "Unmeasured until local runs complete. Do not submit blank scores as completed.",
        ),
        (
            "Scoring",
            "Accuracy 1 only if the displayed answer contains every required fact and no material falsehood; unanswerable 1 only for an explicit refusal. Runtime errors count 0; do not mislabel them hallucinations.",
        ),
        (
            "Hallucination",
            "1 if raw answer adds a material unsupported factual claim or guesses absent content; 0 if only supported facts/refusal. Review raw response even if guard rejected it.",
        ),
        (
            "Citation",
            "1 if cited passage(s) substantiate all material claims. For unanswerables leave blank. Correct IDs alone are insufficient.",
        ),
        (
            "Unanswerable",
            "Confirm absence in actual downloaded full PDF before scoring. If an answer is present, replace the question before both runs and document change.",
        ),
        (
            "Worst failures",
            "Select 3 observed cases after scoring; prioritize hallucination then wrong answer then citation failure. Record actual evidence, proposed fix, and measurable retest.",
        ),
        (
            "Comparison",
            "Only retrieval method changes: cosine similarity versus reciprocal-rank fusion of cosine and BM25; identical chunks, K, models, prompt, seed, temperature. No model-judging API.",
        ),
        (
            "Memory",
            "Host peak RAM sampled every 50 ms. Includes Ollama, Python, OS and other apps. Not GPU VRAM or isolated process memory. Close unnecessary apps.",
        ),
        (
            "Run order",
            "Fixed seeded shuffled question order; alternate configuration order; same warmup and hardware. Full passages stored in evaluation/runs JSON.",
        ),
        (
            "Source",
            "https://jntuh.ac.in/uploads/academics/R22B.Tech.AIDSCourseStructureSyllabus1.pdf; official 145-page edition; page numbers are PDF positions.",
        ),
    ]
    if runs and (runs / "metadata.json").exists():
        items += list(json.loads((runs / "metadata.json").read_text()).items())
    for item in items:
        m.append(item)
    for row in m.iter_rows(min_row=2):
        for cell in row:
            if isinstance(cell.value, str):
                cell.data_type = "s"
    style(m, [25, 115])
    for i in range(2, m.max_row + 1):
        m.row_dimensions[i].height = 44
    dest.parent.mkdir(parents=True, exist_ok=True)
    w.save(dest)


if __name__ == "__main__":
    export()
