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
  - **Other Agents (Claude Code, Cursor, Codex, etc.)**: Enable a browser MCP server (such as Chrome DevTools MCP or Playwright MCP) if you want live form filling. **Mode A** (dataset and document export) works on all agents with zero browser setup.
