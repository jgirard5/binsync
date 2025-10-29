## Branching strategy

We're using a basic GitFlow pattern.

| Branch type | Base branch | Merge target                             | Purpose                                           |
|-------------|-------------|------------------------------------------|---------------------------------------------------|
| `feature/*` | `develop`   | `develop`                                | New features or improvements.                     |
| `bugfix/*`  | `develop`   | `develop`                                | Non-critical fixes discovered during development. |
| `hotfix/*`  | `main`      | `main` → then merged back into `develop` | Urgent production fixes.                          |

### Rules

- Never commit directly to `main` or `develop`.
- Create branches using `feature/`, `bugfix/`, or `hotfix/` prefixes.
- Run `pre-commit run -a` before pushing.
- Open pull requests:
    - `feature/*` and `bugfix/*` → `develop`
    - `develop` → `main` when ready for production
    - `hotfix/*` → `main`, then back-merge to `develop`

### Example commands

```bash
# Create a new feature branch
git checkout develop
git pull
git checkout -b feature/login-page

# After finishing work
git push -u origin feature/login-page
gh pr create --base develop --head feature/login-page --title "Add login page"
