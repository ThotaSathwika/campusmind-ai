# CampusMind AI

**Ask a curriculum question and check the answer against the original PDF.**

[Quick start](#quick-start) · [Technology stack](#technology-stack) · [Architecture](docs/ARCHITECTURE.md) · [Evaluation](docs/EVALUATION.md) · [License](LICENSE)

CampusMind AI is a local question-answering assistant for the 145-page JNTUH R22 B.Tech Artificial Intelligence and Data Science syllabus. It retrieves three passages, asks a small language model to answer and displays the supporting text with page numbers. Students can open the evidence before relying on an answer.

**Maintainer** — Thota Sathwika

**Release** — 1.0.0 · Local curriculum assistant

## Review the project

| Resource | What to look for |
| --- | --- |
| [Three-minute demo with narration](demo/CampusMind-AI-Thota-Sathwika.mp4) | Download the MP4 if the preview is unavailable. At 2:05, compare practical hours with credits on page 1. |
| [Download AI Evaluation (.xlsx)](https://raw.githubusercontent.com/ThotaSathwika/campusmind-ai/main/reports/AI_Evaluation.xlsx) | All 25 questions, reference answers, both outputs, scores, timing and memory |
| [Results and three failures](reports/RESULTS.md) | Linux CPU reference measurements and limitations |
| [Download Top 25 Universities (.xlsx)](https://raw.githubusercontent.com/ThotaSathwika/campusmind-ai/main/reports/University_Scoring.xlsx) | 25 institutions, 125 feature assessments, public evidence and five pilot proposals |
| [One-page project note](docs/Tools-Time-Week-One.pdf) | Tools, time estimate and first-week plan |
| [Engineering plan](docs/WEEK_ONE.md) | Public syllabus pilot, review criteria and next steps |

The Linux benchmark and the demo use Qwen2.5 0.5B and All-MiniLM. A Mac with existing supported models may select a different pair. Use the local evaluation command below to measure that device.

## Explore the workspace

Run `app.py` once and switch between 12 views in the sidebar. The dashboard, benchmark, university comparison, test links, demo, downloads and project notes work without a PDF or Ollama. The curriculum explorer, exact search and saved notes use the same session as Ask AI. Download your notes before leaving.

**Local AI** uses the setup below. If Ollama is unavailable, the app labels the fallback and searches the PDF for matching entries or excerpts. To try the hosted experience locally, run `CAMPUSMIND_MODE=search python -m streamlit run app.py`.

**Streamlit Community Cloud** — Choose this repository, branch `main`, entry point `app.py` and Python 3.12. In Advanced settings → Secrets, add the following top-level setting before deploying.

```toml
CAMPUSMIND_MODE = "search"
```

This starts on Dashboard and skips Ollama. On first curriculum access, the app fetches the official JNTUH PDF and checks its SHA-256. If the download fails, follow the upload prompt for the same public edition. Hosted questions are processed on the server. Use only public information. Search mode provides cited lookups and excerpts, without generative AI. The video and performance figures describe the local reference setup.

## Quick start

Open [Ollama](https://ollama.com/download) and use Python 3.11 or 3.12. On an M1 Mac, prefer native arm64 Python. Open Terminal in the extracted repository root.

### Get the code

Download and extract the ZIP or use Git.

```bash
git clone https://github.com/ThotaSathwika/campusmind-ai.git
cd campusmind-ai
```

Allow time for the first download and indexing. A ten-minute launch is a target, not a measured guarantee. If you already have Python and Ollama, follow the fresh installation steps below. The app runs without internet after setup. Keep the local port private when handling restricted material.

### Existing CampusMind installation

If the original virtual environment is still in `~/Downloads/CampusMind-AI/.venv`, the launcher can reuse it. You can also activate an existing environment first. Stop any earlier Streamlit session with Control+C.

```bash
bash mac.sh check
bash mac.sh run
```

### Fresh installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --no-cache-dir -r requirements.txt
bash mac.sh check
bash mac.sh run
```

The check reports free disk space, available memory and missing models without downloading them. The first run downloads the [official JNTUH PDF](data/source_information.md) and missing models, verifies the PDF and caches embeddings. Open [the local app](http://127.0.0.1:8501). After setup, try a fresh question offline with Ollama still running.

**Try this question** — What prerequisite is specified for AD303PC Data Structures?

The reference answer is *Programming for Problem Solving* on PDF page 43. Expand the cited passage and compare it with the original. This is a reference answer for testing. Actual model output can vary.

## Technology stack

| Component | Technology | Purpose |
| --- | --- | --- |
| Application | Python, Streamlit | Chat, source inspection and local metrics |
| Inference | Ollama on 127.0.0.1 | Local generation and embeddings |
| Generation | Qwen2.5 0.5B by default | Short answers based on retrieved text |
| Embeddings | All-MiniLM 22M by default | Encode questions and passages |
| Document processing | PyMuPDF | Extract text with one-based PDF page numbers |
| Search | NumPy, BM25, reciprocal rank fusion | Compare semantic and hybrid retrieval |
| Measurement | psutil, Python performance counter | Sample host RAM and measure elapsed time |
| Reporting | openpyxl, JSON | Record responses and prepare Excel review sheets |
| Quality checks | unittest, GitHub Actions | Test source handling, retrieval, settings and dataset integrity |

## How it works

```mermaid
flowchart LR
  A[PDF] --> B[Page-local passages]
  B --> C[Cached vectors]
  C --> D[Dense or hybrid search]
  Q[Question] --> D
  D --> E[Three passages]
  E --> F[Local Qwen]
  F --> G{Citation IDs valid?}
  G -->|Yes| H[Answer and evidence]
  G -->|No| I[Show matching excerpt or ask for clarification]
```

### Explore the curriculum

Choose a sample question or type a course name. Expand a source and select **Open page** to inspect the original PDF. Use **Browse curriculum** to jump to any page. Use **Find in PDF** for exact text search without Ollama. Use **Saved answers** to download notes before closing your session. For best results include a course code in each question.

Hybrid search prioritizes exact course matches. A complete matching table row or labelled prerequisite can supply an answer directly. When a generated answer cannot be verified, the interface can show a labelled passage or invite a more specific question.

### Running on an 8 GB MacBook Air

The M1 profile limits context to 2,048 tokens, generation to 160 tokens, embeddings to four inputs per batch and chat history to five turns. Ollama is asked to unload models after each generation and final embedding batch. Reloading may add latency.

A clean setup uses about 444 MB of model downloads, plus the Python environment, Ollama and temporary storage. Before downloading missing assets, the launcher reserves 2 GiB of free disk space plus an estimate for missing models. This profile has no hard RAM cap. First-run timing and peak memory on an M1 have yet to be measured.

Setup reuses supported installed models, including Qwen2.5 1.5B, Qwen3 1.7B and Nomic Embed Text where available. Check the sidebar after an AI request or the benchmark metadata for the actual pair. See [model selection](src/profile.py) for the priority order.

## Tests and evaluation

Run these commands in the activated environment.

```bash
python -m unittest discover -s tests -v
```

Unit tests use synthetic PDFs and mocked model calls. GitHub Actions tests both Python 3.11 and 3.12 on Linux and macOS, using one hosted runner per operating system. The Streamlit smoke test exercises source citations, saved answers and exact PDF search. These checks do not measure live M1 inference. For a live comparison, stop Streamlit and run the following command.

```bash
bash mac.sh evaluate
```

The runner sends 25 questions through each retrieval method. It saves raw responses and metadata under `evaluation/m1_runs/` and creates `reports/M1_Evaluation.xlsx`. Back up existing results before repeating. Follow the [manual scoring guide](docs/EVALUATION.md) to assess accuracy, citation support, hallucinations and the three worst failures.

## Repository guide

| Path | Contents |
| --- | --- |
| [app.py](app.py) · [workspace.py](workspace.py) | Streamlit navigation, curriculum search and interactive reports |
| [setup_local.py](setup_local.py) · [mac.sh](mac.sh) | Installation checks and local launcher |
| [src/](src/) | Model settings, search and citation validation |
| [evaluation/](evaluation/) | Benchmark, question set and workbook exporter |
| [tests/](tests/) | Automated checks |
| [reports/](reports/) | University scoring workbook and supporting data |
| [docs/](docs/) | Architecture, evaluation and publishing instructions |
| [.github/](.github/) | CI workflow and review templates |

## Scope and limitations

A recognized citation ID only confirms that the passage was retrieved. Read it to verify the claim. PDF table extraction can lose column relationships. Small models can omit facts or refuse valid questions. Use the public curriculum for this demonstration. Keep private records and local logs out of Git.

[University research](https://raw.githubusercontent.com/ThotaSathwika/campusmind-ai/main/reports/University_Scoring.xlsx) covers 25 selected private Indian universities. The scores reflect published evidence, and tied scores represent equal rubric outcomes. They do not establish procurement intent.

## License and attribution

The [MIT license](LICENSE) applies to original project code. The curriculum, models and dependencies retain their own terms. See [third-party notices](THIRD_PARTY_NOTICES.md), [contributing](CONTRIBUTING.md) and [security](SECURITY.md).

Review the raw outputs and scoring decisions before using the benchmark to make deployment decisions.
