# markdown-link-checklist

Paste Markdown and get a checklist of links, anchors, and TODOs

## Use case

This is a small browser-based micro app for Writers and open-source maintainers. It focuses on one practical workflow and runs entirely locally in the browser.

## What it does

- Paste Markdown
- Extract links and anchor references
- Highlight TODO/FIXME markers
- Export review checklist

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
