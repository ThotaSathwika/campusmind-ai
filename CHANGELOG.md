# Changelog

## Unreleased

- Recover automatically from interrupted or invalid embedding caches using atomic writes.
- Preserve model responses as literal text in newly exported evaluation workbooks.
- Reject missing or incorrect explicitly supplied curriculum PDFs early.
- Add regression checks for cache recovery, PDF validation, literal workbook text and the interactive Streamlit flow.

Historical benchmark files are unchanged.

## 1.0.0-rc.1

First packaged release candidate for the M1 configuration.

- Added setup checks for compatible installed tags and free storage.
- Reduced the context to 2,048 tokens and retrieval to three passages.
- Added page citations, dense and hybrid evaluation, and a 25-question reference set.
- Added GitHub Actions checks, contribution templates and documentation.

Live Apple Silicon inference, setup timing and benchmark results remain unverified.
