"""Run both retrieval configurations on the same laptop, preserving raw evidence."""

import argparse, json, platform, random, time
from pathlib import Path
from datetime import datetime, timezone
import psutil
from src.rag import Assistant, MODEL, EMBED, WORDS, OVERLAP, K
from evaluation.workbook import export
from src.profile import CTX, OUTPUT


def main(reference=False):
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="evaluation/m1_runs")
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    q = json.loads((Path(__file__).parent / "questions.json").read_text())
    bot = Assistant()
    meta = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "cpu": platform.processor(),
        "logical_cores": psutil.cpu_count(),
        "ram_mib": round(psutil.virtual_memory().total / 1048576),
        "source_sha256": bot.sha,
        "pdf_pages": bot.pages,
        "chunks": len(bot.chunks),
        "model": bot.model,
        "model_digest": bot.model_digest,
        "embedding": bot.embedding,
        "embed_digest": bot.embed_digest,
        "chunk_words": WORDS,
        "overlap_words": OVERLAP,
        "top_k": K,
        "temperature": 0,
        "seed": 42,
        "num_ctx": CTX,
        "num_predict": OUTPUT,
        "num_batch": 512 if reference else 64,
        "num_thread": 2 if reference else "auto",
        "keep_alive": "15m" if reference else 0,
        "order": "fixed seeded shuffled questions; alternate mode order by question; warmup excluded",
    }
    (out / "metadata.json").write_text(json.dumps(meta, indent=2))
    for mode in ("dense", "hybrid"):
        bot.answer("What is this syllabus about?", mode)
    ordered = q.copy()
    random.Random(42).shuffle(ordered)
    results = {"dense": {}, "hybrid": {}}
    for i, row in enumerate(ordered):
        for mode in (("dense", "hybrid") if i % 2 == 0 else ("hybrid", "dense")):
            try:
                result = bot.answer(row["question"], mode)
            except Exception as e:
                result = {"status": "error", "error": str(e)}
            results[mode][row["id"]] = result
            (out / (mode + ".json")).write_text(
                json.dumps(results[mode], indent=2, ensure_ascii=False)
            )
            print(
                row["id"], mode, result["status"], result.get("seconds", ""), flush=True
            )
    if reference:
        return
    export(out, Path("reports/M1_Evaluation.xlsx"))
    print(
        "Fill the manual scores, hallucination flags and citation correctness in reports/M1_Evaluation.xlsx."
    )


if __name__ == "__main__":
    main()
