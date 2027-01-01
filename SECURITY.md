# Security and privacy

This prototype runs on a single computer. Keep Streamlit and Ollama bound to loopback. The app has no multi-user authentication. Use public teaching material only. The first setup contacts the publisher and downloads any missing models. The document, cached vectors and evaluation outputs remain on disk.

For a security concern, use GitHub private vulnerability reporting if enabled. Otherwise contact the maintainer privately through their GitHub profile if a channel is listed. Avoid including sensitive details in public issues. Include the affected revision, impact and a minimal demonstration using synthetic data.

The setup checks the PDF hash. A matching passage ID confirms retrieval, but a human must check whether the text supports each claim.
