# Publish to GitHub from macOS

Suggested repository name — **campusmind-ai**

Suggested description — Local curriculum Q&A with page citations, Ollama, Streamlit and a dense versus hybrid retrieval benchmark for Apple Silicon.

Suggested topics — python, streamlit, ollama, rag, apple-silicon, semantic-search, bm25, education, local-llm

1. Extract the ZIP. On GitHub create an empty repository named campusmind-ai. Leave automatic README, license and gitignore creation unchecked because these files are already included.
2. Open Terminal in the folder containing README.md. Run the following commands. Inspect the staged list before committing. This method includes hidden folders such as .github and .streamlit.

```bash
git init -b main
git add .
git status --short
git diff --cached --stat
```

3. Confirm there are no personal recordings, keys, virtual environments, logs or downloaded models. Replace YOUR_USERNAME below with your GitHub username. Use GitHub authentication when prompted.

```bash
git commit -m "Add CampusMind AI local curriculum assistant and evaluation suite"
git remote add origin https://github.com/YOUR_USERNAME/campusmind-ai.git
git push -u origin main
```

4. Verify that the README displays on the repository homepage. Inspect the Actions tab and confirm the test jobs finish. Test the setup from a fresh clone before sharing the URL.
5. Generated local results are ignored by Git. To publish a reviewed workbook, remove private information and copy it to reports/Reviewed_Evaluation.xlsx, then commit that file separately.

The project includes its own MIT license. No repository owner or public URL is assumed.
