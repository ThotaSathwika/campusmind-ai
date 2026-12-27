# Evaluation protocol

The [question set](../evaluation/questions.json) contains 10 direct questions, 10 reasoning questions and 5 questions intended to have no document answer. Check all reference facts and negative questions against the exact edition before the run. Keep these three groups in order because the Excel formulas use fixed ranges.

## Controlled comparison

The baseline ranks by cosine similarity. The experiment adds BM25 via reciprocal rank fusion and reranks exact curriculum matches. Both modes use the same answer checks. Score a lookup or excerpt as correct only if it fully answers the question. An unverified output is a failed answer. Hold the PDF, question set, prompt, models, temperature, context, top three passages and device constant. One preliminary query per mode is excluded. The runner uses a seeded shuffle and alternates which method answers first. Timings include model reloads when they occur.

Run `bash mac.sh evaluate` once and retain metadata.json, dense.json and hybrid.json. Inspect each for errors. Preserve failed attempts separately and correct operational issues before reporting a complete comparison.

| Metric | How to calculate it |
| --- | --- |
| Accuracy | Fully correct displayed responses including correct refusals divided by 25 |
| Hallucination rate | Raw responses with an unsupported material factual claim divided by 25 |
| Citation correctness | Fully supported responses divided by 20 answerable questions |
| Mean latency | Mean end-to-end seconds for 25 measured calls in a mode |
| Peak host RAM | Highest sampled system memory used in MiB, including other processes |

In each answer sheet, enter 0 or 1 in the yellow scoring cells. Check raw text even when the guard withheld it. A refusal on an answerable item scores zero for correctness and citation support. Leave citation scores blank for the five negative questions. Explain ambiguous cases in reviewer notes.

Record three observed failures with question IDs, evidence, a likely cause, a proposed fix and a retest criterion. If fewer than three failures occurred, say so. Check the Comparison sheet after recalculation in Excel.

Host memory is sampled about every 50 ms. Brief spikes can be missed. Apple Silicon shares memory between CPU and GPU. These figures cannot isolate the app's footprint or prove an 8 GB ceiling. The separate Linux reference run uses a warm profile. See reports/RESULTS.md.
