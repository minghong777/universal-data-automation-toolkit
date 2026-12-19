# Update this GitHub repository

The public repository is [minghong777/universal-data-automation-toolkit](https://github.com/minghong777/universal-data-automation-toolkit) on branch `main`. Clone it into its own project directory. Do not reuse a parent folder's Git history.

```bash
git clone https://github.com/minghong777/universal-data-automation-toolkit.git
cd universal-data-automation-toolkit
git rev-parse --show-toplevel
git status --short
git remote -v
```

The Git root must be **the project folder**. `git remote -v` should show only the repository above.

## Checks before a later update

```bash
.venv/bin/python -m pytest -q
.venv/bin/python scripts/release_check.py
git status --short --untracked-files=all
git add --dry-run .
```

Review names as well as content. Only fictional files under `samples/` are intended for publication. `private_data/`, `.env*`, virtual environments, local artifacts and secrets are ignored. A `.gitignore` rule does not protect secrets already committed; inspect staged content every time. The scanner is a heuristic aid, not a guarantee.

Use your own public-facing name and a GitHub-provided **noreply email** if you do not want a personal email in public history:

```bash
git config --local user.name "YOUR_PUBLIC_NAME"
git config --local user.email "YOUR_GITHUB_NOREPLY_EMAIL"
```

Stage, inspect, and commit locally before any push:

```bash
git add .
git diff --cached --stat
git diff --cached --name-only
git diff --cached --check
git diff --cached
git commit -m "Describe the reviewed change"
```

Do not commit if you see private records, `.env`, tokens, private paths, or unrelated projects. Push only after the repository owner approves the destination. Do not use force push to replace remote history.

```bash
git fetch origin main
git status
git push -u origin main
```

After a successful push, compare local and remote commit IDs and inspect GitHub Actions:

```bash
git rev-parse HEAD
git ls-remote origin refs/heads/main
```

Required contents include README, `app.py`, `toolkit/`, `samples/`, `tests/`, `PORTFOLIO.md`, `docs/` (including privacy and deployment notes) and dependency files.

## Presentation notes

- Keep the repository description and topics aligned with the implemented tool: Python, Streamlit, spreadsheet cleaning, CSV/Excel/JSON conversion, PDF text extraction, and file organization.
- Confirm screenshot links render in the README. Use [PORTFOLIO.md](../PORTFOLIO.md) as the job-application case study.
- Deploy or update the Streamlit app only after reviewing [DEPLOYMENT.md](DEPLOYMENT.md). Publish a live demo URL only after opening and testing it.
- For later updates, inspect `git diff`, run checks, commit, and only then push.

Official references: [GitHub CLI](https://cli.github.com/manual/), [GitHub's local-project publishing guide](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github?platform=linux).
