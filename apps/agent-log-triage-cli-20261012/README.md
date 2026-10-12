        # agent-log-triage-cli

        Triage agent run logs into blockers, actions, and next prompts

        A small, installable command-line tool for founders and operators using AI-assisted workflows.
        Pure Python standard library — no runtime dependencies.

        ## What it does

        - Read an agent transcript or log file
- Extract blockers, actions, owners, and follow-up prompts
- Score each item by urgency
- Write a reusable Markdown runbook

        ## Install

        ```bash
        pip install .
        ```

        ## Usage

        ```bash
        agent-log-triage-cli --help
        ```

        ## Develop & test

        ```bash
        pip install pytest
        pytest
        ```

        ## License

        MIT
