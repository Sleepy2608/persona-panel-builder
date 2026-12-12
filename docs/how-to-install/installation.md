# Installation

## Option 1: Install via Skills CLI (Recommended)

Install globally for all supported agents (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Omit `--global` to install only into the current project:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

## Option 2: Manual Setup for Antigravity, Cursor, or Claude Code

1. Clone this repository or download the `skills/persona-panel-builder/` directory.
2. Copy `skills/persona-panel-builder/` into either:
   - **Project-local skills**: `<your-project>/.agents/skills/persona-panel-builder/`
   - **Global user skills (Antigravity)**: `~/.gemini/config/skills/persona-panel-builder/`
   - **Global user skills (Claude Code)**: `~/.claude/skills/persona-panel-builder/`
3. Verify discovery by asking your agent to list or use the `persona-panel-builder` skill.

## Option 3: Install from GitHub Release Archive

1. Download `persona-panel-builder-v1.2.1.tar.gz` from the repository's **Actions** or **Releases** page.
2. Extract it into your skills directory:
   ```bash
   tar -xzf persona-panel-builder-v1.2.1.tar.gz -C ~/.gemini/config/skills/
   ```

## Verify Local Installation

From the repository root, run the public unit test suite:

```bash
python -m unittest discover -s tests -v
```
