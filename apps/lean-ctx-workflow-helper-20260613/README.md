# lean-ctx-workflow-helper

Turn finance admin notes into a prioritized checklist inspired by active GitHub builders

## Use case

This is a small browser-based micro app for UK freelancers and small businesses. It focuses on one practical workflow and runs entirely locally in the browser.

## What it does

- Paste invoice, receipt, or expense rows
- Flag missing fields and risky assumptions
- Calculate totals with transparent local rules
- Export a clean review checklist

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
