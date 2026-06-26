# csv-toolkit-cli

Clean, validate, and reshape messy CSV files from the terminal

## Use case

This is a small browser-based micro app for data engineers and analysts. It focuses on one practical workflow and runs entirely locally in the browser.

## What it does

- Detect delimiter, encoding, and header issues
- Validate column types and flag bad rows
- Filter, rename, and reorder columns
- Write a cleaned CSV plus a quality report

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
