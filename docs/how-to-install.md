# How to Install

## Prerequisites

- **Python 3.10+** (standard library handles form parsing, social/news fetching, panel validation, CSV, and JSON exports).
- **Optional Excel Dependency**: Install `openpyxl` if you want multi-sheet `.xlsx` workbook exports (`--xlsx`):
  ```bash
  pip install openpyxl
  ```
- **Optional Browser Automation (Mode B - Live Form Filling)**:
  - **Antigravity**: Works out of the box via the built-in Browser Subagent (users do not need to open F12/DevTools manually).
  - **Other Agents (Claude Code, Cursor, Codex, etc.)**: Use an available browser MCP server (such as Chrome DevTools MCP or Playwright MCP), or install optional `playwright` with `python -m pip install playwright` and run `scripts/fill_google_form.py --channel chrome` with installed Chrome (`msedge` for Edge). For `--channel chromium`, install a Playwright browser with `python -m playwright install chromium` if needed. **Mode A** (CSV, JSON, and Excel export) needs no browser setup. See [CLI reference](./cli-reference.md#5-fill_google_formpy).

---

## Option 1: Install via Skills CLI (Recommended)

```bash
npx skills add Sleepy2608/persona-panel-builder
```

## Option 2: Manual Setup for Antigravity, Cursor, or Claude Code

1. Clone this repository or download the `skills/persona-panel-builder/` directory.
2. Copy `skills/persona-panel-builder/` into either:
   - **Project-local skills**: `<your-project>/.agents/skills/persona-panel-builder/`
   - **Global user skills (Antigravity)**: `~/.gemini/config/skills/persona-panel-builder/`
3. Verify discovery by asking your agent to list or use the `persona-panel-builder` skill.

## Option 3: Install from GitHub Release Archive

1. Download `persona-panel-builder-v1.0.0.tar.gz` from the repository's **Actions** or **Releases** page.
2. Extract it into your skills directory:
   ```bash
   tar -xzf persona-panel-builder-v1.0.0.tar.gz -C ~/.gemini/config/skills/
   ```

## Verify Local Installation

From the repository root, run the public unit test suite:

```bash
python -m unittest discover -s tests -v
```
