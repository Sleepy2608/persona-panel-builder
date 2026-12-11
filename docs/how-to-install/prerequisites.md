# Prerequisites

- **Python 3.10+**: Standard library handles form parsing, social/news fetching, HTML table extraction, panel validation, CSV, JSON, Markdown, and plain-text exports.
- **Optional Export Dependencies**:
  - Excel workbooks (`--xlsx`):
    ```bash
    pip install openpyxl
    ```
  - Word persona profiles (`--persona-docx`):
    ```bash
    pip install python-docx
    ```
  - PDF persona profiles (`--persona-pdf`):
    ```bash
    pip install reportlab
    ```
- **Optional Browser Automation (Mode B - Live Form Filling)**:
  - **Antigravity**: Works out of the box via the built-in Browser Subagent (users do not need to open F12/DevTools manually).
  - **Other Agents (Claude Code, Cursor, Codex, etc.)**: Use an available browser MCP server (such as Chrome DevTools MCP or Playwright MCP), or install optional `playwright` (`python -m pip install playwright`) and run `scripts/fill_google_form.py --channel chrome` with installed Chrome (`msedge` for Edge, or `python -m playwright install chromium` for `--channel chromium`). **Mode A** (dataset and document export) works on all agents with zero browser setup. See [CLI Reference](../cli-reference/validation-and-export.md#3-fill_google_formpy).
