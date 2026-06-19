        # cloud-cost-savings-cli

        Turn raw cloud spend exports into a prioritized savings checklist

        A small, installable command-line tool for consultants and cloud engineers.
        Pure Python standard library — no runtime dependencies.

        ## What it does

        - Read a cloud cost CSV/JSON export
- Group line items by service, owner, and cost-risk
- Rank the biggest savings opportunities
- Emit a Markdown action checklist for a client follow-up

        ## Install

        ```bash
        pip install .
        ```

        ## Usage

        ```bash
        cloud-cost-savings-cli --help
        ```

        ## Develop & test

        ```bash
        pip install pytest
        pytest
        ```

        ## License

        MIT
