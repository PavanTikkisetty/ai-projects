# tty-logger

Lightweight CLI tool to log and timestamp terminal sessions locally without network dependency.

## Use case

This is a small browser-based micro app for system admins and developers who need auditable, offline terminal session records. It focuses on one practical workflow and runs entirely locally in the browser.

## What it does

- Automatically logs all stdin/stdout from terminal sessions with ISO timestamps
- Supports session tagging via environment variables (e.g., TTYLOG_TAG=deploy-prod)
- Writes logs to encrypted, append-only local files with SHA-256 integrity hashes
- Provides a read-only viewer to replay sessions with syntax-highlighted output
- No network calls — fully offline, zero dependencies beyond Python 3.9+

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
