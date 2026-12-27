# Architecture

## Preparing the document

The launcher checks available storage and installed Ollama tags. Setup verifies the original PDF against its recorded SHA256 and checks for 145 pages. PyMuPDF extracts sorted text. Each passage contains up to 110 words with 20 words of overlap. Each starts and ends on one PDF page. For example, P43C1 identifies the first passage on PDF page 43.

The embedding client sends batches of four passages to local Ollama. The cache key includes the document hash, embedding tag and digest, and chunk settings. NumPy loads the vector array without pickle. Changing the embedding model or source changes the cache key.

## Answering a question

1. Encode the question with the same embedding model used for the index.
2. Calculate cosine scores from normalized vectors. In hybrid mode, also rank passages by BM25 keyword relevance.
3. Fuse the two lists using reciprocal rank fusion. Each occurrence earns 1 / (60 + one-based rank). Only positive lexical matches contribute from BM25. Hybrid search then prioritizes complete course lookups, matching course codes and full keyword coverage.
4. Supply three passages to Qwen with an instruction to cite their IDs or refuse when evidence is insufficient.
5. Resolve source labels to retrieved passages. Direct lookups take priority. Reject unknown labels and unsupported numeric tokens. This conservative check can also reject valid calculated totals. Show a matching excerpt separately if possible. Preserve the raw response for benchmark review. Display supporting passages separately from other retrieval candidates.

The application shows previous turns but sends each question independently. The local server runs on loopback. Setup requires internet for missing assets. Cached files remain until locally removed.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Cannot reach Ollama | Start the desktop app and run `ollama list`. The app uses port 11434. |
| Model missing | Run `bash mac.sh check` and then `bash mac.sh run` online. |
| Disk check fails | Review `df -h ~` and macOS Storage. Do not remove model files needed by other projects. |
| Download blocked | Download the exact PDF linked in the source note and run `python setup_local.py --pdf "/path/to/file.pdf"` in the activated environment. |
| High memory pressure | Stop other model sessions and avoid simultaneous evaluation and UI sessions. Inspect Activity Monitor. |
| Wrong citation | Compare the cited text with the original PDF, then log the question ID and selected retrieval mode. |
