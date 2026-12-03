# Flask CRUD Application

A Flask CRUD application for managing a list of items, improved as part of the IS650 GitHub Repository Improvement Project (Fall 2026, Grant Brooks, solo).

## Original Repository

- **Upstream:** https://github.com/ishado/flask-crud-app
- **Fork (this repo):** https://github.com/CuddleClutch/flask-crud-app

## Original Functionality

The upstream repo is a minimal Flask app that performs CRUD operations on a single `items` table in SQLite. Items originally had three fields — `id`, `name`, and `description`. The UI is rendered with Jinja2 templates and styled with Tailwind CSS (CDN). Routes cover listing items on the index page, adding an item, editing an item, and deleting an item. There was no form validation, no CSRF protection, no flash messaging, no automated tests, no pinned dependencies, and no CI.

## Improvements

Each improvement lives on its own branch, stacked on the previous one. The `Improvement-3` branch contains all three improvements and is the final deliverable.

### Improvement 1 — Flask-WTF forms, CSRF protection, flash messages
**Branch:** `Improvement-1` (off `main`)

- Added `forms.py` with an `ItemForm` class using Flask-WTF and WTForms validators (`DataRequired`, `Length`).
- Enabled `CSRFProtect` in `app.py` and set a `SECRET_KEY` (environment-overridable).
- Rewrote `add` and `edit` routes to be form-driven, validating via `form.validate_on_submit()` and re-rendering the template with field errors on failure.
- Added flash messages for successful create/update/delete actions.
- Updated `base.html` to render a flash-alert block with Tailwind styling.
- Updated `add.html` and `edit.html` to render WTForms fields, CSRF tokens, and per-field error messages.
- Added a CSRF token to the inline delete form in `index.html`.

### Improvement 2 — Expanded schema and search/category filter
**Branch:** `Improvement-2` (off `Improvement-1`)

- Expanded the `items` schema with `category`, `created_at`, and `updated_at` columns via an idempotent `ALTER TABLE` migration in `init_db()` so existing databases upgrade cleanly.
- Added `q` and `category` query parameters to the index route with a parameterized `WHERE` clause (name/description `LIKE` match plus exact category match).
- Added a category dropdown populated dynamically from `SELECT DISTINCT category`.
- Updated `index.html` with a search input, category dropdown, a category column, and timestamp display.
- Added a `category` field to `ItemForm`, `add.html`, and `edit.html`.

### Improvement 3 — Pytest suite, pinned requirements, GitHub Actions CI
**Branch:** `Improvement-3` (off `Improvement-2`) — final deliverable

- Added a pinned `requirements.txt` (Flask, Flask-WTF, pytest).
- Refactored the DB path into `app.config['DATABASE']` (env-overridable) so tests can point at a temporary SQLite file.
- Added `tests/conftest.py` with a client fixture that disables CSRF and uses a temp DB per test.
- Added `tests/test_crud.py` covering index, add (success and validation failure), edit, missing item, delete, and search/filter — 7 tests, all passing.
- Added `.github/workflows/test.yml` to run `pytest -q` on every push and pull request against Python 3.11.

## Installation

### Prerequisites
- Python 3.9+ (CI runs on 3.11)
- pip

### Steps

```bash
git clone https://github.com/CuddleClutch/flask-crud-app.git
cd flask-crud-app
git checkout Improvement-3

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 in a browser.

## Testing

From the project root with the virtual environment active:

```bash
pytest -q
```

The test suite uses a temporary SQLite database per test (CSRF disabled in test config) and covers:
- Rendering the index page
- Adding a valid item
- Validation failure (missing required name)
- Editing an item
- Handling a missing item id
- Deleting an item
- Search and category filter query parameters

GitHub Actions (`.github/workflows/test.yml`) runs the same suite on every push and pull request.

## AI / Copilot Use

AI assistance (Claude Code) was used throughout this project for:
- Reading the upstream code and writing the proposal.
- Scaffolding Flask-WTF forms, the CSRF setup, flash-message rendering, the schema migration, the search/filter logic, the pytest fixtures and tests, and the GitHub Actions workflow.
- Drafting this README.

All changes were reviewed and committed by the author. No code was copied from sources other than the upstream fork and AI-generated suggestions.

## Deviations from Proposal

The implementation follows the original proposal with no substantive deviations. Minor notes:
- Branch names use hyphens (`Improvement-1`, `Improvement-2`, `Improvement-3`) because Git branch names cannot contain spaces.
- Branches are stacked rather than merged — each improvement branch is cut from the previous one, and `Improvement-3` is the final deliverable containing all three improvements. `main` is left matching the upstream fork.

## Project Structure

```
flask-crud-app/
├── app.py                      # Flask app: routes, init_db, config
├── forms.py                    # Flask-WTF ItemForm
├── requirements.txt            # Pinned dependencies
├── database.db                 # SQLite database (auto-created)
├── templates/
│   ├── base.html               # Base layout + flash messages
│   ├── index.html              # List + search + category filter
│   ├── add.html                # Add form (WTForms)
│   └── edit.html               # Edit form (WTForms)
├── static/
│   └── style.css               # Legacy (unused)
├── tests/
│   ├── conftest.py             # Client fixture (temp DB, CSRF off)
│   └── test_crud.py            # Route + validation + filter tests
└── .github/workflows/
    └── test.yml                # CI: pytest on push/PR
```

## License

MIT (unchanged from upstream).
