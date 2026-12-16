# Demo video

> [!TIP]
> A full walkthrough video of the skill in action is available in this folder: [`skill_demo.mp4`](./skill_demo.mp4).

# Tested link

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Use this form for video demonstration only; do not submit real survey data.

# Example prompt

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Use a slash command so the agent finds the skill directly, and replace `{survey link}` with your target form URL (Google Forms, Typeform, etc.).

# Where are video outputs saved?

## 1. Videos recorded by `persona-panel-builder` (`fill_google_form.py`)

Recordings are saved under the directory where you run the command:

- With a workspace open: `<project-root>/outputs/videos/<run-name>/` (with a cleanup log at `<project-root>/outputs/videos/README.md`)
- Without a workspace (Antigravity scratch directory):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Pass `--video-dir <path>` to save somewhere else, or `--record-video false` to save PNG screenshots only under `outputs/screenshots/<run-name>/`.

## 2. Default screen recording paths (OS and common tools)

| Tool | Default path |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (or `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |
