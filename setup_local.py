"""Check storage and use only the missing models on the same loopback server."""

import argparse, os, shutil, urllib.request
from pathlib import Path
import pymupdf, psutil
from src.rag import PDF, SOURCE, Assistant, digest, api
from src.profile import choose, plan, check_space, SIZES_MB

SHA = "078c8da6f05dc9592e0d1f362d932ccfe2903e15683a694b7a973edff56322fc"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Report only, no download")
    parser.add_argument("--pdf", type=Path)
    args = parser.parse_args()
    if args.pdf is not None:
        if not args.pdf.is_file():
            parser.error("--pdf must point to an existing curriculum PDF.")
        if digest(args.pdf) != SHA:
            parser.error("--pdf does not match the official curriculum edition.")
    PDF.parent.mkdir(parents=True, exist_ok=True)
    model_dir = Path(os.environ.get("OLLAMA_MODELS", "~/.ollama/models")).expanduser()
    while not model_dir.exists():
        model_dir = model_dir.parent
    free = min(shutil.disk_usage(p).free for p in [model_dir, PDF.parent])
    print(
        f"Free disk {free/2**30:.2f} GiB | Available RAM estimate {psutil.virtual_memory().available/2**30:.2f} GiB"
    )
    installed = {m["name"] for m in api("/api/tags")["models"]}
    missing = plan(installed)
    print("Local model selection", *choose(installed))
    print(
        "Missing",
        missing,
        "Estimated extra model download",
        sum(SIZES_MB[n] for n in missing),
        "MB",
    )
    if missing or not PDF.is_file() or digest(PDF) != SHA:
        check_space(free, missing)
    elif free < 2 * 1024**3:
        print("Low free space. Free up disk space for macOS swap before heavy use.")
    if args.check:
        return
    old = PDF.parents[2] / "CampusMind-AI" / "data" / "curriculum.pdf"
    if not PDF.exists() or digest(PDF) != SHA:
        candidate = args.pdf or old
        temp = PDF.with_suffix(".part")
        try:
            if candidate.exists():
                if digest(candidate) != SHA:
                    raise RuntimeError(
                        "Wrong curriculum edition. Use " + SOURCE + " with --pdf PATH."
                    )
                shutil.copyfile(candidate, temp)
            else:
                print("Downloading official curriculum", SOURCE)
                urllib.request.urlretrieve(SOURCE, temp)
            if digest(temp) != SHA:
                raise RuntimeError("Unexpected PDF. Check the publisher version.")
            temp.replace(PDF)
        finally:
            temp.unlink(missing_ok=True)
    with pymupdf.open(PDF) as doc:
        if len(doc) != 145:
            raise RuntimeError("Expected 145 pages.")
    for name in missing:
        print("Pulling", name, flush=True)
        result = api("/api/pull", {"model": name, "stream": False})
        if result.get("status") != "success":
            raise RuntimeError(str(result))
    bot = Assistant()
    print("Ready", bot.pages, "pages,", len(bot.chunks), "passages")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(str(exc))
