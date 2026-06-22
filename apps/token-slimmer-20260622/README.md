# token-slimmer

Reduce LLM prompt token usage by extracting essential code signatures and comments.

## Use case

This is a small browser-based micro app for developers using LLMs for code assistance. It focuses on one practical workflow and runs entirely locally in the browser.

## What it does

- Parse Python and JavaScript files to extract function signatures, class definitions, and docstrings
- Generate a compact token‑efficient summary suitable for LLM prompts
- Estimate token count of the summary using a simple heuristic
- Support ignore patterns via .gitignore‑style configuration
- Output summary as JSON or plain text for easy piping

## How to use

1. Open `index.html` in a browser, or run `python3 -m http.server 8000` in this folder and open `http://127.0.0.1:8000`.
2. Use the sample data to understand the workflow.
3. Replace the sample data with your own.
4. Export, copy, or print the result depending on the app.

## Privacy

All processing happens in your browser. No data is sent to a server.

## Files

- `index.html` — complete app UI, styling, and logic.
- `README.md` — use case and instructions.
- `tests/verify_app.py` — lightweight verification checks.

## License

MIT
