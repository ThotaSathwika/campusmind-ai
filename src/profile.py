"""Small local model choices. Never silently select a larger or remote model."""

MODEL = "qwen2.5:0.5b"
EMBED = "all-minilm:22m"
CTX, OUTPUT, BATCH = 2048, 160, 4
SIZES_MB = {MODEL: 398, EMBED: 46}


def choose(installed):
    def pick(options):
        return next((n for n in options if n in installed), options[0])

    return (
        pick([MODEL, "qwen2.5:1.5b", "qwen3:1.7b"]),
        pick(
            [
                EMBED,
                "all-minilm:latest",
                "all-minilm:33m",
                "nomic-embed-text:v1.5",
                "nomic-embed-text:latest",
            ]
        ),
    )


def plan(installed):
    return [name for name in choose(installed) if name not in installed]


def check_space(free, missing):
    # Leave space for macOS swap and temporary files. This is a local policy.
    required = 2 * 1024**3 + sum(SIZES_MB[n] * 1_200_000 for n in missing)
    if free < required:
        raise RuntimeError(
            f"Only {free/1024**3:.2f} GiB free. Free up {(required-free)/1024**3:.2f} GiB more for this setup's safety reserve. No files deleted."
        )
