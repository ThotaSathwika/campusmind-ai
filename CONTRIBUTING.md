# Contributing

Follow the [installation guide](README.md) and create a branch for one focused change. Use public or synthetic fixtures for tests. Keep inference on loopback and retain a path for low-memory devices.

Run these checks from the repository root with your environment activated.

```bash
bash -n mac.sh
python -m compileall -q app.py setup_local.py src evaluation tests
python -m unittest discover -s tests -v
```

When changing retrieval, record the model tags, document hash and retrieval settings. Compare the same question set in both modes. Explain any changed gold answers with source pages. Never submit personal student records or unredacted diagnostic logs.

Open a pull request describing the change, test results, and any impact on answer quality, latency or memory. Treat reviewers respectfully and keep feedback specific to the work.
