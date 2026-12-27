"""Match curriculum entries and resolve references only within retrieved evidence."""

import re

STOP = set(
    """a an the is are was be what which where how when who why does do did this that
in at of on to from for as and or with by can you tell me about give show list
many please course courses subject carry has have specified listed syllabus curriculum
jntuh r22 b tech""".split()
)


def terms(text):
    text = re.sub(r"\b(pre|co)[ -]+requisite", r"\1requisite", text.lower())
    text = re.sub(r"\b([a-z]{2})[ -]+(\d{3}[a-z]{2})\b", r"\1\2", text)
    words = re.findall("[a-z0-9]+", text)
    names = {
        "prerequisites": "prerequisite",
        "corequisites": "corequisite",
        "credits": "credit",
        "laboratory": "lab",
        "labs": "lab",
        "codes": "code",
    }
    return [names.get(w, w) for w in words if w not in STOP]


def lookup(question, source):
    """Accept only a single complete table row or a labelled course requirement."""
    query = set(terms(question))
    text = source["text"]
    field = query & {"code", "credit", "prerequisite", "corequisite"}
    if len(field) != 1:
        return
    target = query - field
    if not target:
        return
    if field & {"code", "credit"}:
        for line in text.splitlines():
            match = re.fullmatch(
                r"\s*(?:\d+\.?\s+)?([A-Z]{2}\d{3}[A-Z]{2})\s+(.+?)\s+\d+\s+\d+\s+\d+\s+(\d+(?:\.\d+)?)\s*",
                line,
            )
            if match:
                code, title, credit = match.groups()
                if target in (
                    set(terms(title)),
                    {code.lower()},
                    set(terms(title)) | {code.lower()},
                ):
                    return f"{' '.join(title.split())} · {code} · {credit} credits"
    else:
        header = re.search(r"(?m)^\s*([A-Z]{2}\d{3}[A-Z]{2}):[ \t]*(.+)$", text)
        if not header or target not in [
            set(terms(x)) for x in (*header.groups(), header.group())
        ]:
            return
        label = "Pre" if "prerequisite" in field else "Co"
        hit = re.search(
            r"(?im)^\s*"
            + label
            + r"[- ]?requisites?\s*:\s*(.+?)(?=\n\s*\n|\n\s*(?:Co-?requisite|Course Objectives))",
            text,
            re.S,
        )
        if hit and len(hit[1]) < 300:
            return " ".join(hit[0].split())


def evidence_order(question, sources):
    """Keep exact lookups ahead of approximate matches in hybrid search."""
    query = set(terms(question))
    codes = {t for t in query if re.fullmatch("[a-z]{2}[0-9]{3}[a-z]{2}", t)}

    def priority(c):
        words = set(terms(c["text"]))
        return (
            bool(lookup(question, c)),
            len(codes & words),
            bool(query and query <= words),
        )

    return sorted(sources, key=priority, reverse=True)


def resolve(raw, sources, question=""):
    by_id = {c["id"]: c for c in sources}
    matches = {}

    def reference(m):
        key = re.sub(r"\s+", "", m[1]).upper()
        if re.fullmatch(r"(?:S|SOURCE)?[1-9]\d?", key):
            n = int(re.search(r"\d+", key)[0])
            if n <= len(sources):
                key = sources[n - 1]["id"]
        elif re.fullmatch(r"(?:PAGE|P\.?)\d+", key):
            same = [
                c["id"] for c in sources if str(c["page"]) == re.search(r"\d+", key)[0]
            ]
            if len(same) == 1:
                key = same[0]
        if key in by_id:
            matches[key] = by_id[key]
            return "[" + key + "]"
        return "[?]"

    normalized = re.sub(r"\[([^\[\]]*)\]", reference, raw.strip())
    body = re.sub(r"\[[^]]*\]", "", normalized).strip()
    refusal = body.lower().rstrip(".") == "not found in the document"
    exact = {}
    for c in sources:
        value = lookup(question, c)
        if value:
            exact[value] = c
    if len(exact) == 1:
        value, c = next(iter(exact.items()))
        return f"{value} [{c['id']}]", [c], "lookup"
    numbers = lambda s: set(
        re.findall(r"\b\d+(?:\.\d+)?\b|\b[a-z]{2}\d{3}[a-z]{2}\b", s.lower())
    )
    evidence = " ".join(c["text"] for c in matches.values())
    if (
        matches
        and not refusal
        and body
        and not re.search(r"[\[\]]", re.sub(r"\[P\d+C\d+\]", "", normalized))
        and numbers(body) <= numbers(evidence)
    ):
        return normalized, list(matches.values()), "answered"
    query = set(terms(question))
    # A copied sentence can be traced even if the model forgot its label.
    phrase = " ".join(body.split()).strip(' ."')
    if (
        len(phrase) >= 18
        and query
        and query.intersection(terms(phrase))
        and not re.search(r"[\[\]]", raw)
    ):
        for c in sources:
            if phrase in " ".join(c["text"].split()):
                return f"{phrase} [{c['id']}]", [c], "excerpt"
    for c in sources:
        if query and query <= set(terms(c["text"])):
            return f"{c['text']} [{c['id']}]", [c], "excerpt"
    if refusal:
        return "Not found in the document.", [], "refusal"
    return (
        "I couldn't verify an answer from these passages. Try a course code or open the search results.",
        [],
        "unverified",
    )
