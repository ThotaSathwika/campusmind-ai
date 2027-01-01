# Curriculum benchmark

On this 25-question set, dense search produced 8 correct replies and hybrid search produced 10. The clearest practical gain was the Engineering Workshop question. Both raw replies gave 3. Hybrid retrieval found the table row and the shared lookup returned 2.5 credits. See PDF page 1.

| Measure | Dense | Hybrid |
| --- | ---: | ---: |
| Correct replies | 8/25 (32%) | 10/25 (40%) |
| Mean response time | 6.38 s | 6.36 s |
| Peak RAM used across the host | 2018.61 MiB | 2027.28 MiB |
| Raw hallucinations | 7/25 (28%) | 10/25 (40%) |
| Fully supported correct answers | 3/20 | 5/20 |

## Three failures to fix first

### H10, hybrid

A real page citation accompanied a false elective rule. The response could mislead a student choosing electives. The validator accepts an existing source label without checking whether the text supports the rule. Retrieve the elective headings and lab rule together. Require both group names and the one-to-one constraint on pages 3 and 4.

### H02, both

The raw model proposed 22 credits for the two project stages. The assistant withheld this answer. A table places practical hours next to credits, and the model confuses the columns. Preserve the column names, select credits and calculate the sum in code. The retest must show 3 + 11 = 14 on page 3.

### E10, both

Both runs returned Hadoop without a citation. The user saw no verified answer. The citation check cannot resolve a short answer without a source label. Match a proposed answer to a unique sentence in the correct course outcomes. Cite page 90 only when the sentence supports the requested use.

## How to interpret the numbers

The local Linux x86-64 CPU run used Ollama 0.11.10, Qwen2.5 0.5B, All-MiniLM 22M, two inference threads and a batch setting of 512. Both models stayed loaded. Each mode got one excluded warm-up. The runner alternated which mode went first. The PDF, model pair, question order, top three passages, prompt and answer checks remained fixed. Only retrieval changed. These measurements cannot predict timing or memory on an M1 Mac.

Each score is a provisional content review. Correct, fully supported passages count when they directly answer the question. Missing answers, unrelated excerpts and partial comparisons score zero. A factual claim that misidentifies the requested value or invents information counts as a raw hallucination even if the app blocks it. Correct but incomplete facts and refusals do not. The five out-of-scope items earn credit for a clear refusal.

[Review decisions](reference/review.json) store correctness, unsupported raw claim, full citation support and rationale in that order. The five out-of-scope rows use a zero placeholder for citation support and are excluded from the 20-item denominator. See [raw dense results](reference/dense.json), [raw hybrid results](reference/hybrid.json) and [runtime metadata](reference/metadata.json).

## Reproduce the warm reference test

Use an isolated Ollama installation with both default model tags and enough memory for both. Configure Ollama with OLLAMA_MAX_LOADED_MODELS=2 and OLLAMA_NUM_PARALLEL=1 before starting the server. After setup, run the following in the activated environment.

```bash
OPENBLAS_NUM_THREADS=1 python -m evaluation.reference --out reports/rerun
```

The default Mac launcher instead unloads models between calls to reduce memory pressure. Use the [local protocol](../docs/EVALUATION.md) to score that run independently. Do not use the reference scores for another model or run. This small development set includes examples from the interface. Test additional unseen questions before a campus rollout.
