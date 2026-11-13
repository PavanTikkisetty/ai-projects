# agent-log-triage-cli

Triage agent run logs into blockers, actions, and next prompts

## Use case

This is a small browser-based micro app for founders and operators using AI-assisted workflows. It focuses on one practical workflow and runs entirely locally in the browser.

## What it does

- Read an agent transcript or log file
- Extract blockers, actions, owners, and follow-up prompts
- Score each item by urgency
- Write a reusable Markdown runbook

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
