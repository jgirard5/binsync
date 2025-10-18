# BinSync

## Getting Started

### 1. Clone the Repo

```bash
git clone https://github.com/uva-cs3240-f25/project-b-26.git
```

### 2. Set Up a Virtual Environment

#### Windows

```bash
cd project-b-26
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

#### macOS/Linux

```bash
cd project-b-26
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Create the `.env` File

```bash
cp .env.example .env
```

Edit the `.env` file to hold the variables needed. Reach out to the team to get the secret values.

Example `.env` content:

```
DEBUG=True
DJANGO_SECRET_KEY=secret-key

GOOGLE_CLIENT_ID=client-id
GOOGLE_CLIENT_SECRET=client-secret

ADMIN_SIGNUP_CODE=admin-code
```

**IMPORTANT:** Do not share the `.env` file or ever commit it to version control.

### 4. Run Migrations and Start the Server

```bash
python manage.py migrate
python manage.py runserver
```

## Code Style and Pre-commit Hooks

The project uses `Black` and `isort` for code formatting and `flake8` for linting. To ensure these are run automatically
pre-commit hooks have been set up. Before making any commits, install the pre-commit hooks with:

```bash
pre-commit install
```

After installing, the pre-commit hooks will run on every commit. Additionally, the hooks can be run manually on all
files
with:

```bash
pre-commit run --all-files
```

Please ensure that the code passes all checks before pushing changes.


