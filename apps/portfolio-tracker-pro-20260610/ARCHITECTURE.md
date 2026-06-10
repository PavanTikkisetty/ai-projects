# Architecture: portfolio-tracker-pro

A dependency-free Python app with three layers:

1. `app.core` — deterministic business logic and feature catalogue.
2. `app.server` — stdlib HTTP interface with HTML landing page and JSON endpoints.
3. `app.cli` — local command-line interface for automation and demos.

No API keys or secrets are required. Runtime configuration should be supplied via environment variables and must never be committed.
