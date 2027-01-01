"""CampusMind • local curriculum workspace."""

import base64
import hashlib
import html
import re
import os
import workspace as ws


import pymupdf
import streamlit as st
from src.rag import Assistant, PDF, SOURCE, digest
from setup_local import SHA

st.set_page_config(page_title="CampusMind AI", page_icon="📚", layout="wide")
state = st.session_state
state.setdefault("turns", [])
state.setdefault("saved", [])
state.setdefault("draft", "")


def graphic():
    """Inline vector illustration. No external fonts or image requests."""
    windows = "".join(
        f'<path d="M{x} 201v-34a6 6 0 0 1 12 0v34" fill="#14474b"/>'
        for x in range(108, 468, 23)
    )
    columns = "".join(
        f'<path d="M{x} 144v63" stroke="#ffebbd" stroke-width="10"/><path d="M{x-7} 148h14M{x-7} 204h14" stroke="#ffebbd" stroke-width="5"/>'
        for x in range(216, 370, 28)
    )
    trees = "".join(
        f'<ellipse cx="{x}" cy="{210-h//2}" rx="{h//5}" ry="{h//2}" fill="{color}"/><path d="M{x} 221v-{h-24}" stroke="#123e44" stroke-width="2"/>'
        for x, h, color in [
            (68, 82, "#4c9c8b"),
            (108, 67, "#83c4a5"),
            (147, 47, "#28776e"),
            (419, 92, "#4c9c8b"),
            (452, 68, "#91cfae"),
            (489, 109, "#347e74"),
        ]
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 240">
    <circle cx="313" cy="155" r="151" fill="#24575a"/><circle cx="313" cy="155" r="127" fill="#31716d"/>
    <circle cx="313" cy="155" r="103" fill="#ffcc83"/>
    <path fill="#418b7d" d="M0 221Q95 82 190 156T400 137T540 94V240H0"/>
    <path fill="#1e615d" d="M0 237Q84 139 200 175T430 159L520 122V240H0"/>
    <path d="M120 74l9 4 10-9M142 51l8 5 11-8M404 41l8 4 8-9" stroke="#b8e2ca" fill="none" stroke-width="2"/>
    <path d="M99 209v-64h375v64" fill="#dbab78"/><path d="M93 145h389" stroke="#ffebbd" stroke-width="7"/>
    {windows}<path d="M198 210v-78h184v78" fill="#27605d"/>
    <path d="M291 90V32" stroke="#ffe4ad" stroke-width="3"/><path d="M292 33l35 9-35 10" fill="#ff9974"/>
    <path d="M247 115V99a44 44 0 0 1 88 0v16" fill="#16776e"/><path d="M270 108q0-39 21-53 21 14 21 53" fill="#56ae91"/>
    <path d="M186 136l105-49 104 49z" fill="#ebaa70" stroke="#fff0c6" stroke-width="6"/>
    <circle cx="291" cy="115" r="10" fill="#16474b"/><path d="M291 108v7l5 2" fill="none" stroke="white" stroke-width="2"/>
    {columns}<path d="M195 141h192M195 210h192M187 219h208" stroke="#f7d59e" stroke-width="7"/>
    {trees}<path d="M0 240q97-51 236-17l107 1q106-34 177-15v31" fill="#0d343a"/>
    <path d="M263 221h51l47 19H217" fill="#d8a677"/></svg>"""
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


st.markdown(
    """<style>
.stMainBlockContainer,.block-container{max-width:1160px;padding:3.6rem 4% 2rem}
[data-testid=stSidebar]{border-right:1px solid #dce5e3}
[data-testid=stSidebarUserContent]{padding-top:1.5rem}
.brand{font:750 23px system-ui;letter-spacing:-1px;display:flex;gap:9px;align-items:center;margin-bottom:12px}
.mark{background:#0e5856;color:#f7d394;border-radius:12px;padding:5px 10px;font-size:23px}
.tag{font:700 11px system-ui;letter-spacing:1.7px;color:#36726e;text-transform:uppercase;margin:8px 0}
.hero{margin-bottom:14px;background:#103e43 url('ART') no-repeat right bottom;background-size:48% auto;color:white;padding:32px 4%;border-radius:23px;overflow:hidden}
.hero h1{font:500 clamp(32px,3.5vw,54px)/1.02 Georgia,serif!important;letter-spacing:-1.7px;color:#fffaf0!important;padding:12px 0!important}
.hero em{color:#ffda9c}.hero small{color:#b5e5d8;font:700 11px system-ui;letter-spacing:1.7px}
.hero p{color:#dbebe6;margin:0;width:53%;font-size:15px;line-height:1.45}
div[data-testid=stForm]{background:white;border:1px solid #d8e5e3;box-shadow:0 5px 18px #173d4609;padding:14px;border-radius:18px}
div[data-testid=stTextInput] input{font-size:16px}
.stButton button,.stFormSubmitButton button,.stDownloadButton button{border-radius:12px;min-height:42px;font-weight:600}
.stFormSubmitButton button,.stButton button[kind=primary]{background:#106c65;border-color:#106c65;color:white}
.stButton button:hover,.stFormSubmitButton button:hover{box-shadow:0 4px 12px #225d5820;transform:translateY(-1px)}
div[class*="st-key-prompt_"] button{background:#fff;min-height:118px;padding:16px;justify-content:start;text-align:left;border:1px solid #dbe4e4}
div[class*="st-key-prompt_"] button p{white-space:normal!important;display:block!important;overflow:visible!important;text-overflow:clip!important;text-align:left;line-height:1.45;font-size:15px}
div[class*="st-key-prompt_"] button strong{display:block;color:#106c65;font-size:13px;margin-bottom:9px}
div[class*="st-key-prompt_"] button:hover{border-color:#208b80;background:#f3fcf7}
div[data-testid=stExpander] details{background:white;border-radius:14px}
.reply{white-space:pre-wrap;overflow-wrap:anywhere;font:400 17px/1.65 system-ui}
.ask{font:650 21px/1.35 system-ui;letter-spacing:-.55px;overflow-wrap:anywhere;margin:4px 0 12px}
.doc{margin-bottom:10px;padding:16px;background:#edf5f2;border-radius:14px;color:#153c40;line-height:1.45}
.doc small{color:#446863}
@media(max-width:740px){.hero{background-size:175px auto;padding:20px 18px 74px}.hero p{width:90%}.hero h1{font-size:33px!important}.block-container{padding:3.8rem 1rem 2rem}div[class*="st-key-prompt_"] button{min-height:72px}.hero small{font-size:10px}}
@media(prefers-reduced-motion:reduce){button:hover{transform:none!important}}
</style>""".replace("ART", graphic()),
    unsafe_allow_html=True,
)


def markup(content):
    st.markdown(content, unsafe_allow_html=True)


def label(text):
    markup(f'<div class="tag">{html.escape(text)}</div>')


def clear():
    state.turns = []
    state.draft = ""
    state.view = "Ask AI"


def fill(question):
    state.view = "Ask AI"
    state.draft = question


@st.cache_resource(show_spinner="Preparing your local search index…")
def load(version):
    return Assistant()


@st.cache_data(show_spinner=False)
def inspect_pdf(version):
    if digest(PDF) != SHA:
        return 0
    with pymupdf.open(PDF) as doc:
        return len(doc)


@st.cache_data(show_spinner="Reading the curriculum…", max_entries=1)
def page_texts(version):
    with pymupdf.open(PDF) as doc:
        return [" ".join(page.get_text(sort=True).split()) for page in doc]


@st.dialog("Curriculum reader", width="large")
def reader(start, term=""):
    page = st.number_input("PDF page", 1, pages, int(start), key=f"reader_{start}")
    with pymupdf.open(PDF) as doc:
        sheet = doc[page - 1]
        if term:
            for box in sheet.search_for(term)[:30]:
                sheet.add_highlight_annot(box)
        st.image(
            sheet.get_pixmap(matrix=pymupdf.Matrix(1.45, 1.45), alpha=False).tobytes(
                "png"
            ),
            use_container_width=True,
        )


def setup():
    st.subheader("Connect your curriculum")
    st.write(
        "Choose the official 145-page JNTUH R22 AI & Data Science PDF. CampusMind checks its edition before saving it on this device."
    )
    st.link_button("Download from JNTUH ↗", SOURCE)
    upload = st.file_uploader("Select the downloaded curriculum", type=["pdf"])
    if upload:
        if hashlib.sha256(upload.getbuffer()).hexdigest() != SHA:
            st.error(
                "This file doesn’t match the supported edition. Use the JNTUH download above."
            )
        elif st.button("Use this curriculum", type="primary"):
            PDF.parent.mkdir(exist_ok=True)
            if PDF.exists():
                import tempfile

                backups = PDF.parent.parent / ".cache"
                backups.mkdir(exist_ok=True)
                with tempfile.NamedTemporaryFile(
                    dir=backups, suffix=".pdf.bak", delete=False
                ) as backup:
                    backup.write(PDF.read_bytes())
            tmp = PDF.with_suffix(".part")
            tmp.write_bytes(upload.getbuffer())
            tmp.replace(PDF)
            st.rerun()
    st.stop()


with st.sidebar:
    markup('<div class="brand"><span class="mark">◈</span> CampusMind AI</div>')
    st.button(
        "＋  New question", type="primary", use_container_width=True, on_click=clear
    )

    label("Workspace")
    hosted = os.getenv("CAMPUSMIND_MODE", "").lower() == "search"
    view = st.radio("Workspace", ws.VIEWS, key="view", index=1 if hosted else 0,
                    label_visibility="collapsed")
    st.divider()
    st.caption("Use public curriculum questions only. A shared app processes queries on its server.")

if ws.render(view):
    st.stop()

if not PDF.exists():
    try:
        ws.fetch_pdf(PDF, SHA)
    except (OSError, ValueError):
        st.warning("Automatic download failed. Use the official PDF below.")
version = PDF.stat().st_mtime_ns if PDF.is_file() else None
pages = inspect_pdf(version) if version else 0
if not pages:
    setup()

if view == "Curriculum explorer":
    st.title("Curriculum explorer")
    page_no = st.number_input("Go to PDF page", 1, pages, 1)
    with pymupdf.open(PDF) as document:
        page = document[page_no - 1]
        st.image(page.get_pixmap(matrix=pymupdf.Matrix(1.45, 1.45)).tobytes("png"),
                 use_container_width=True)
    st.stop()

with st.sidebar:
    label("Your curriculum")
    markup(
        f'<div class="doc"><b>AI &amp; Data Science</b><br><small>JNTUH · R22 · {pages} pages</small></div>'
    )
    if st.button("Browse curriculum", use_container_width=True):
        reader(1)
    mode = "PDF search" if hosted else st.radio(
        "Retrieval", ["hybrid", "dense", "PDF search"],
        format_func=lambda v: {"hybrid": "Keywords + meaning", "dense": "Meaning only",
                               "PDF search": "PDF search · no model"}[v])
    if mode != "PDF search" and state.get("models"):
        st.text(state.models)
    st.markdown(f"[Official curriculum ↗]({SOURCE})")
    st.caption("Saved answers last for this session.")


def present(q, r, key):
    markup(f'<div class="ask">{html.escape(q)}</div>')
    kind = {
        "excerpt": "Matching excerpt",
        "lookup": "Curriculum entry",
        "answered": "Answer",
        "unverified": "Try another search",
        "refusal": "No clear match",
    }.get(r["status"], "Result")
    label(f"{kind}  ·  {r['seconds']:.1f} s")
    if r.get("fallback"):
        st.info("Ollama was unavailable. Showing PDF search results instead.")
    if r.get("mode") == "PDF search":
        st.caption("PDF search · exact entries and excerpts only")
    body = re.sub(r"\[P(\d+)C\d+\]", r"[page \1]", r["answer"])
    if r["status"] == "refusal":
        body = "I couldn’t confirm this in the retrieved passages. Try a course code or search the PDF directly."
    markup(f'<div class="reply">{html.escape(body)}</div>')
    for c in r["cited"]:
        with st.expander(f"Source  ·  Page {c['page']}  ·  {c['id']}"):
            st.text(c["text"])
            if st.button(f"Open page {c['page']}", key=f"{key}_{c['id']}"):
                reader(c["page"])
    other = [c for c in r["retrieved"] if c not in r["cited"]]
    if other:
        with st.expander(
            "Other search results" if r["cited"] else "View search results",
            expanded=not r["cited"],
        ):
            for c in other:
                if st.button(
                    f"Page {c['page']} · {c['id']}", key=f"hit{key}_{c['id']}"
                ):
                    reader(c["page"])
                st.text(c["text"])
    item = (q, r)
    saved = item in state.saved
    a, b = st.columns(2)
    if a.button(
        "Remove from saved" if saved else "Save answer",
        key=f"save_{key}",
        use_container_width=True,
    ):
        if saved:
            state.saved.remove(item)
        else:
            state.saved.append(item)
        st.rerun()
    b.button(
        "Edit question",
        key=f"edit_{key}",
        on_click=fill,
        args=(q,),
        use_container_width=True,
    )


if view == "Find in PDF":
    st.title("Find in PDF")
    st.caption(
        "Search the entire curriculum for an exact phrase, even with Ollama closed."
    )
    term = st.text_input(
        "Search words or course code",
        placeholder="Try AD303PC or Data Structures",
        max_chars=120,
    ).strip()
    if term:
        results = []
        for i, text in enumerate(page_texts(version), 1):
            match = re.search(re.escape(" ".join(term.split())), text, re.I)
            if match:
                results.append(
                    (i, text[max(0, match.start() - 90) : match.end() + 140])
                )
        st.write(f"{len(results)} matching pages")
        if len(results) > 6:
            batch = st.selectbox(
                "Result group",
                range(0, len(results), 6),
                format_func=lambda i: f"{i+1}–{min(i+6,len(results))}",
            )
        else:
            batch = 0
        for page, snippet in results[batch : batch + 6]:
            with st.container(border=True):
                st.text(snippet)
                if st.button(f"Read page {page}", key=f"match{page}"):
                    reader(page, term)
    st.stop()

if view == "Saved answers":
    st.title("Saved answers")
    if not state.saved:
        st.info("Select Save answer below a response to keep it here for this session.")
    else:
        export = "\n\n".join(
            q
            + "\n"
            + r["answer"]
            + "\n"
            + "\n".join(
                f"Page {c['page']} · {c['id']}\n{c['text']}" for c in r["cited"]
            )
            for q, r in state.saved
        )
        st.download_button(
            "Download study notes", export, "CampusMind-notes.txt", "text/plain"
        )
        for i, (q, r) in enumerate(reversed(state.saved)):
            with st.container(border=True):
                present(q, r, f"saved{i}")
    st.stop()

if not state.turns:
    markup(
        """<div class="hero"><small>JNTUH &nbsp; / &nbsp; B.TECH &nbsp; / &nbsp; R22</small><h1>Explore your<br><em>curriculum.</em></h1><p>Ask about courses, credits and labs. Check the answer on the original page.</p></div>"""
    )
else:
    label("CampusMind AI   /   JNTUH R22")
if mode == "PDF search":
    st.info("PDF search mode · Exact curriculum entries and excerpts, without a language model.")
with st.form("question"):
    left, right = st.columns([5, 1])
    q = left.text_input(
        "Ask a question",
        placeholder="Ask about a course, code or lab…",
        label_visibility="collapsed",
        key="draft",
        max_chars=1200,
    )
    submit = right.form_submit_button("Ask ↗", type="primary", use_container_width=True)

if not state.turns:
    label("Try a question")
    options = [
        (
            "01   /   Course codes",
            "What is the course code for Python Programming Lab?",
        ),
        ("02   /   Credits", "How many credits does Engineering Workshop carry?"),
        (
            "03   /   Prerequisites",
            "What is the prerequisite for AD303PC Data Structures?",
        ),
    ]
    for i, (col, (title, prompt)) in enumerate(zip(st.columns(3), options)):
        if col.button(
            f"**{title}** {prompt}", key=f"prompt_{i}", use_container_width=True
        ):
            q, submit = prompt, True

if submit:
    if not q.strip():
        st.warning("Enter a question or choose a suggestion.")
    else:
        try:
            requested = mode
            with st.spinner("Reading curriculum passages…"):
                if mode != "PDF search":
                    try:
                        bot = load(version)
                        state.models = f"{bot.model}\n{bot.embedding}"
                        result = bot.answer(q.strip(), mode)
                        result["mode"] = mode
                    except (RuntimeError, OSError, ValueError):
                        mode = "PDF search"
                if mode == "PDF search":
                    result = ws.search(q.strip(), ws.passages(PDF, version))
                    result["fallback"] = not hosted and "PDF search" != requested
            state.turns = ([(q.strip(), result)] + state.turns)[:5]
        except Exception as exc:
            st.warning(
                "AI search is unavailable. Open Ollama and try again, or use Find in PDF."
            )
            with st.expander("Technical details"):
                st.text(str(exc))
        else:
            st.rerun()

for i, (question, result) in enumerate(state.turns):
    if i == 0:
        with st.container(border=True):
            present(question, result, i)
    else:
        with st.expander(f"Earlier · {question[:72]}"):
            present(question, result, i)
