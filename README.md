# RealWorld Playwright + Pytest framework

[![tests](https://github.com/chakrakrish/realworld-playwright-pytest/actions/workflows/tests.yml/badge.svg)](https://github.com/chakrakrish/realworld-playwright-pytest/actions/workflows/tests.yml)

UI and API test automation for [Conduit](https://github.com/realworld-apps/realworld), the RealWorld demo app (a Medium-style blogging site), written in Python with Playwright and Pytest.

It tests the public hosted demo: the web app at `demo.realworld.show` and its REST API at `api.realworld.show`. Every run registers its own users, so runs never depend on shared data and can run in parallel. The hosted demo also isolates every account, so reads send the owner's token, and another user's write attempt returns 404, after which the test checks the article is unchanged.

## What it shows

- **UI and API in one framework.** One Playwright install drives the browser and the REST API.
- **API for setup, UI for the check.** UI tests create their data through the API and only drive the screen under test, which keeps them fast and stable.
- **Sign in once per run.** The UI session is saved as Playwright storage state and reused by every UI test, the same pattern used for SSO session reuse on enterprise apps.
- **Page Object Model with stable locators.** Roles, placeholders and visible text, never CSS paths.
- **Cross-layer assertions.** Publish in the UI, then confirm through the API that the backend stored exactly what was typed.
- **Traceability.** Each test name carries a case ID from [docs/test-cases.md](docs/test-cases.md).
- **CI on every push and daily.** GitHub Actions lints, runs the API and UI suites one after the other (the public demo rate-limits), and keeps HTML and Allure results, screenshots and traces for failures.

## Layout

```
src/conduit/
  api/client.py      REST client on Playwright's APIRequestContext
  pages/             page objects: login, editor, article
  data.py            unique test data per call
  settings.py        URLs and timeouts from environment variables
tests/
  conftest.py        fixtures: API client, fresh users, saved signed-in session
  api/               users, auth, articles, comments
  ui/                sign-in and article journeys
docs/test-cases.md   the written cases the tests trace to
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium

pytest                    # everything
pytest -m smoke           # fast checks
pytest -m api             # API only
pytest -m ui --headed     # watch the browser
```

Reports land in `reports/report.html`. For Allure: `allure serve reports/allure-results`.
Failed UI tests keep a trace in `test-results/`; open it with `playwright show-trace <file>.zip`.

To point the suite at another Conduit deployment, set `CONDUIT_UI_URL` and `CONDUIT_API_URL`.

## Tech

Python 3.11+, Playwright, Pytest, pytest-xdist, pytest-html, Allure, Ruff, GitHub Actions.
