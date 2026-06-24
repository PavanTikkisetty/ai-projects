        # secscan-aggregator

        Combine and summarize multiple security scan outputs into a unified report

        A small, installable command-line tool for security analysts and penetration testers.
        Pure Python standard library — no runtime dependencies.

        ## What it does

        - Parse Nmap XML, Nikto CSV, and OpenVAS JSON outputs
- Deduplicate findings across tools by IP/port/service
- Generate a concise Markdown summary with severity counts
- Export normalized results as JSON for further processing
- CLI flags to filter by severity or port range

        ## Install

        ```bash
        pip install .
        ```

        ## Usage

        ```bash
        secscan-aggregator --help
        ```

        ## Develop & test

        ```bash
        pip install pytest
        pytest
        ```

        ## License

        MIT
