"""Read-only project views and a model-free curriculum search for shared hosts."""
import json
import os
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

import streamlit as st
from openpyxl import load_workbook
from src import rag
from src.evidence import evidence_order, resolve

ROOT = Path(__file__).resolve().parent
GH = "https://github.com/ThotaSathwika/campusmind-ai"
FILES = {
    "AI evaluation": "reports/AI_Evaluation.xlsx",
    "Top 25 universities": "reports/University_Scoring.xlsx",
    "Project note": "docs/Tools-Time-Week-One.pdf",
    "Narrated demo": "demo/CampusMind-AI-Thota-Sathwika.mp4",
}
VIEWS = ["Ask AI", "Dashboard", "Curriculum explorer", "Find in PDF", "Saved answers",
         "AI evaluation", "Performance analytics", "University rankings",
         "Test results", "Project demo", "Downloads", "About"]
MODES = ("dense", "hybrid")


@st.cache_data(show_spinner=False)
def data(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


@st.cache_resource(show_spinner="Fetching the official JNTUH curriculum…")
def fetch_pdf(path, expected):
    # Never replace a user's existing local edition.
    path.parent.mkdir(exist_ok=True)
    with urlopen(rag.SOURCE, timeout=15) as response:
        blob = response.read(30_000_001)
    if len(blob) > 30_000_000:
        raise ValueError("PDF too large")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(blob)
    tmp = Path(temp.name)
    try:
        if rag.digest(tmp) != expected:
            raise ValueError("Unexpected edition")
        if not path.exists():
            os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return True


@st.cache_resource(show_spinner="Indexing curriculum text…", max_entries=1)
def passages(path, version):
    return rag.chunks_from_pdf(path)[0]


def search(question, chunks):
    start = time.perf_counter()
    scores = rag.bm25(question, chunks)
    hits = [chunks[i] for i in (-scores).argsort(kind="stable") if scores[i] > 0]
    sources = evidence_order(question, hits)[:rag.K]
    answer, cited, status = resolve(rag.REFUSAL, sources, question)
    return dict(answer=answer, cited=cited, status=status, retrieved=sources,
                seconds=time.perf_counter() - start, mode="PDF search")


def download(label):
    path = ROOT / FILES[label]
    st.download_button(f"Download {label} · {path.suffix[1:].upper()}",
                       path.read_bytes(), path.name, key="get_" + label)


def go(page):
    st.session_state.view = page


def dashboard():
    st.markdown('<div class="hero"><small>CAMPUSMIND &nbsp; / &nbsp; OVERVIEW</small>'
                '<h1>From questions<br>to <em>evidence.</em></h1>'
                '<p>Explore the JNTUH curriculum, inspect recorded answers and compare campus pilots.</p></div>',
                unsafe_allow_html=True)
    meta = data("reports/reference/metadata.json")
    for col, (name, number) in zip(st.columns(3), [
        ("Curriculum pages", meta["pdf_pages"]),
        ("Test questions", len(data("evaluation/questions.json"))),
        ("Universities", len(data("reports/university_scored.json"))),
    ]):
        col.metric(name, number)
    st.divider()
    for col, (target, title, detail) in zip(st.columns(3), [
        ("Ask AI", "Check a prerequisite", "Find AD303PC and open page 43 to verify the requirement."),
        ("AI evaluation", "Compare answers", "Inspect both runs and the reasoning behind each score."),
        ("University rankings", "Explore the shortlist", "Compare evidence for a first departmental pilot."),
    ]):
        with col.container(border=True):
            st.subheader(title)
            st.write(detail)
            st.button(target + " →", on_click=go, args=(target,))
    st.button("Watch the narrated walkthrough", on_click=go, args=("Project demo",))


def benchmark(view):
    st.title(view)
    meta = data("reports/reference/metadata.json")
    st.caption(f"Recorded Linux CPU benchmark · {meta['utc'][:10]} · {meta['model']} + "
               f"{meta['embedding']} · These measurements belong to the reference machine.")
    review = data("reports/reference/review.json")
    if view == "Test results":
        st.subheader("Automated checks")
        if os.getenv("CAMPUSMIND_MODE", "").lower() == "search":
            st.markdown(f"[![Latest main workflow]({GH}/actions/workflows/tests.yml/badge.svg?branch=main)]({GH}/actions/workflows/tests.yml)")
        st.markdown(f"[Latest workflow runs]({GH}/actions/workflows/tests.yml) · "
                    f"[Test suite]({GH}/tree/main/tests)")
        st.write("GitHub reports the current status for Ubuntu and macOS. "
                 "Run the unit tests locally from the project folder.")
        st.code("python -m unittest discover -s tests -v", language="bash")
        st.subheader("Three recorded benchmark failures")
        for case, problem, cause, fix in review["failures"]:
            with st.container(border=True):
                st.markdown("**" + case + "**")
                st.write(problem)
                st.caption(cause)
                st.write("Proposed fix — " + fix)
        return
    runs = {m: data(f"reports/reference/{m}.json") for m in MODES}
    questions = data("evaluation/questions.json")
    level = st.selectbox("Difficulty", ["All", "Easy", "Hard", "Unanswerable"])
    subset = [q for q in questions if level in ("All", q["difficulty"])]
    if view == "Performance analytics":
        st.caption(f"{len(subset)} questions · Only retrieval changes. Hybrid adds keyword search.")
        rows = []
        for m in MODES:
            results = [runs[m][q["id"]] for q in subset]
            marks = [review[m][q["id"]] for q in subset]
            n = len(results)
            rows.append({"Retrieval": m.title(),
                         "Accuracy (%)": round(100 * sum(x[0] for x in marks) / n, 1),
                         "Raw hallucinations (%)": round(100 * sum(x[1] for x in marks) / n, 1),
                         "Mean seconds": round(sum(x["seconds"] for x in results) / n, 2),
                         "Peak host MiB": round(max(x["host_peak_mib"] for x in results), 2)})
        st.dataframe(rows, hide_index=True, use_container_width=True)
        st.bar_chart(rows, x="Retrieval", y=["Accuracy (%)", "Raw hallucinations (%)"],
                     stack=False, color=["#147D82", "#DA804F"])
        st.caption("Accuracy scores the displayed answer. Hallucinations are judged on raw "
                   "model output before validation. RAM includes the entire host.")
        st.link_button("Read measurement protocol", GH + "/blob/main/docs/EVALUATION.md")
    else:
        rows = [{"ID": q["id"], "Question": q["question"],
                 **{m.title(): review[m][q["id"]][0] for m in MODES}} for q in subset]
        st.caption("1 = correct · 0 = incorrect. Select a question below the table to inspect the answers.")
        st.dataframe(rows, hide_index=True, use_container_width=True,
                     column_config={"Question": st.column_config.TextColumn(width="large")})
        q = st.selectbox("Inspect question", subset, format_func=lambda x: x["id"] + " · " + x["question"])
        st.write("**Reference**", q["gold"])
        st.caption("Expected PDF pages · " + (", ".join(map(str, q["pages"])) or "None"))
        for col, m in zip(st.columns(2), MODES):
            with col.container(border=True):
                row = runs[m][q["id"]]
                correct, hallucination, supported, note = review[m][q["id"]]
                st.subheader(m.title())
                st.caption(f"Score {correct}/1 · {row['seconds']:.2f} s · {row['host_peak_mib']:.1f} MiB")
                st.write(row["answer"])
                st.write("**Review**", note)
                with st.expander("Raw response and citations"):
                    st.text(row["raw_answer"])
                    st.write("Raw hallucination", bool(hallucination))
                    for c in row["cited"]:
                        st.caption(f"Page {c['page']}")
                        st.text(c["text"])
    download("AI evaluation")


@st.cache_data(show_spinner=False)
def rubric():
    book = load_workbook(ROOT / FILES["Top 25 universities"], read_only=True)
    try:
        method = list(book["Method"].values)
        pilots = {r[1]: r[3:6] for r in list(book["Top five"].values)[1:]}
        return method, pilots
    finally:
        book.close()


def universities():
    st.title("University rankings")
    st.caption("Private universities in India · Scores measure published evidence. Ties have equal fit.")
    entries = data("reports/university_scored.json")
    method, pilots = rubric()
    features = method[0][1:6]
    with st.expander("How scoring works"):
        st.write("Multiply each rating by its weight, divide by two and sum the five contributions.")
        st.table([{"Feature": f, "Weight": method[1][i], "2 points": method[2][i],
                   "1 point": method[3][i], "0 points": method[4][i]}
                  for i, f in enumerate(features, 1)])
    left, right = st.columns(2)
    name = left.text_input("Search universities").strip().casefold()
    region = right.selectbox("State", ["All"] + sorted({u["state"] for u in entries}))
    selected = {u["name"]: u for u in entries if name in u["name"].casefold()
                and region in ("All", u["state"])}
    if not selected:
        st.info("No universities match. Clear the search or change the state.")
        return
    st.dataframe([{"University": u["name"], "State": u["state"], "Fit / 100": u["score"]}
                  for u in selected.values()], hide_index=True, use_container_width=True)
    names = list(selected)
    chosen = st.multiselect("Compare up to three universities", names, default=names[:2],
                            max_selections=3)
    if chosen:
        st.bar_chart([{"Feature": f, **{n: selected[n]["ratings"][i] for n in chosen}}
                      for i, f in enumerate(features)], x="Feature", y=chosen, stack=False)
    u = selected[st.selectbox("Inspect evidence", names)]
    st.subheader(u["name"])
    if u["name"] in pilots:
        why, pilot, caveat = pilots[u["name"]]
        st.write("**Top five**", why)
        st.write("**Proposed pilot**", pilot)
        st.caption(caveat)
    for f, score, detail in zip(features, u["ratings"], u["evidence"]):
        st.write(f"**{f} · {score}/2**", detail)
    st.markdown(f"[Eligibility source]({u['elig']})")
    for i, url in enumerate(u["urls"], 1):
        st.markdown(f"[{i}. {url.split('/')[2]}]({url})")
    download("Top 25 universities")


def render(view):
    if view == "Dashboard":
        dashboard()
    elif view in ("AI evaluation", "Performance analytics", "Test results"):
        benchmark(view)
    elif view == "University rankings":
        universities()
    elif view == "Project demo":
        st.title("Project demo")
        st.video(str(ROOT / FILES["Narrated demo"]))
        st.caption("Watch the local assistant check Data Structures on page 43 and "
                   "distinguish practical hours from credits on page 1.")
        download("Narrated demo")
    elif view == "Downloads":
        st.title("Downloads")
        for name in FILES:
            download(name)
        st.link_button("Official JNTUH curriculum", rag.SOURCE)
        st.link_button("Source code ZIP", GH + "/archive/refs/heads/main.zip")
    elif view == "About":
        st.title("About CampusMind AI")
        st.write("Built by Thota Sathwika for the JNTUH R22 AI & Data Science curriculum.")
        st.subheader("How answers are produced")
        st.write("PyMuPDF extracts page-specific passages. Local mode uses Ollama embeddings "
                 "and optionally BM25 keyword matching. A small model proposes an answer. "
                 "The app checks citation IDs and looks for structured course entries.")
        st.write("PDF search mode uses BM25 and exact entries or quoted text without model generation. "
                 "Verify the source before making an academic decision.")
        st.markdown(f"[GitHub]({GH}) · [Architecture]({GH}/blob/main/docs/ARCHITECTURE.md) · "
                    f"[Evaluation protocol]({GH}/blob/main/docs/EVALUATION.md)")
    else:
        return False
    return True
