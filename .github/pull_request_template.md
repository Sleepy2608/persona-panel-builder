## Summary

<!-- Briefly describe what this PR changes and why. -->

## Type of Change

- [ ] `feat`: New skill capability, script, or template
- [ ] `fix`: Bug fix or calibration adjustment
- [ ] `refactor`: Code/prompt restructuring without changing behavior
- [ ] `docs`: Documentation or reference updates
- [ ] `ci` / `chore`: Workflow, tooling, or configuration updates

## Verification

<!-- List the commands and checks you ran locally before opening this PR. -->

- [ ] `python -m py_compile` passes on all Python scripts
- [ ] `python -m unittest discover -s tests -v` passes (plus optional `PERSONA_BROWSER_TESTS=1 python -m unittest discover -s tests -p test_form_filling.py -v` when browser filling changes)
- [ ] `SKILL.md` frontmatter, `README.md` + `docs/` relative links, and no em/en-dash formatting rules are valid
- [ ] JSON templates parse cleanly

## Checklist

- [ ] No secrets, `.env`, cookies, `.personal/`, `outputs/`, `runs/`, live run outputs (`*.xlsx`, `responses.*`, `persona-panel.json`, `submission-log.json`), or email lists (`emails*`, `gmails*`, `accounts.json`) are included
- [ ] Any synthetic data examples include appropriate disclosure notes
- [ ] Changes stay scoped to this PR's goal
