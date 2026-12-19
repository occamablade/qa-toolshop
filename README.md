# Toolshop QA Automation
[![CI](https://img.shields.io/github/actions/workflow/status/occamablade/qa-toolshop/api.yml?branch=master&event=push&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/occamablade/qa-toolshop/actions/workflows/api.yml)
![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge)
![requests](https://img.shields.io/badge/requests-34495E?style=for-the-badge)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

[![Telegram](https://img.shields.io/badge/Telegram-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/vanyshqa)
[![Gmail](https://img.shields.io/badge/Gmail-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:bezborodnikov18@gmail.com)

Automated API and browser tests for [Toolshop Sprint 5](https://github.com/testsmith-io/practice-software-testing), a practice e-commerce application. The suite covers the product catalog, search, and shopping cart. This repository contains the tests; Toolshop runs separately.

**Stack:** Python 3.11 · pytest · requests · Pydantic v2 · Playwright

## Test coverage

| Suite                                           | Scenarios |
|:------------------------------------------------| :--- |
| [API: catalog](tests/api/test_products.py)      | Product list and response types; product details match the catalog; missing product returns `404`; pagination has no duplicate or overlapping IDs; search returns relevant results or an empty list. |
| [API: cart](tests/api/test_cart.py)             | Create a cart; add an in-stock item; update and read back quantity; reject out-of-range quantities without adding an item; remove one of two items; delete a cart and verify it is no longer available. |
| [API: async cart](tests/api/test_async_cart.py) |Async cart isolation: verifies that concurrent updates to two carts preserve each cart's own quantity|
| [UI: catalog](tests/ui/test_product.py)         | Search by name and open a matching product; handle no results; reset search; sort by descending price. |
| [UI: cart](tests/ui/test_product.py)            | Add and remove items; recalculate a line total; preserve items and updated quantity after reload; remove one item while keeping the other. |

Cart tests read the resulting state after a change instead of checking only the status of the write request. API fixtures create a fresh cart per test and clean it up afterward. Tests that need available products select them from the catalog rather than relying on hardcoded IDs.

## Run locally

### 1. Start Toolshop

You need Git, Docker with Compose v2, and Python 3.11. On Windows, start Docker Desktop first. If you already have a **seeded local Sprint 5 instance**, skip to step 2.

Run these commands in the directory where you want to keep both repositories:

```sh
git clone https://github.com/testsmith-io/practice-software-testing.git
cd practice-software-testing
docker compose -f docker-compose.prod.yml up --pull missing -d
docker compose -f docker-compose.prod.yml ps
```

Check that the upstream `.env` contains `SPRINT=sprint5` before starting. This uses the upstream [pre-built images](https://github.com/testsmith-io/practice-software-testing/blob/main/docker-compose.prod.yml), rather than building Toolshop from source.

Initialize the database on a **fresh, disposable local instance** once the services are running:

```sh
docker compose -f docker-compose.prod.yml exec laravel-api php artisan migrate:fresh --seed
```

**Warning:** `migrate:fresh --seed` drops existing database tables and recreates the demo data. Do not run it against a shared or existing database you want to keep. See the [upstream local setup guide](https://github.com/testsmith-io/practice-software-testing#readme).

Before running the tests, confirm these pages open:

- **UI:** [http://localhost:4200](http://localhost:4200)
- **API readiness:** [http://localhost:8091/products](http://localhost:8091/products) returns JSON with a non-empty `data` list.
- **Swagger:** [http://localhost:8091/api/documentation](http://localhost:8091/api/documentation)

### 2. Install the test dependencies

From the parent directory of the Toolshop checkout (or any directory where you keep projects):

```sh
git clone https://github.com/occamablade/qa-toolshop.git
cd qa-toolshop
```

**Windows (PowerShell)**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

**macOS / Linux**

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```

If Chromium reports missing system libraries on a supported Linux distribution, see [Playwright's browser dependencies](https://playwright.dev/python/docs/browsers#install-system-dependencies). API-only runs do not need a browser installed.

### 3. Configure the test URLs

From the `qa-toolshop` root (the directory containing `pytest.ini`), copy `.env.example` to `.env`. If you already have a `.env` file, keep it and check the values below instead of overwriting it.

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```sh
cp .env.example .env
```

The template already contains the URLs for the default local Toolshop setup:

```dotenv
BASE_URL=http://localhost:8091
BASE_URL_UI=http://localhost:4200
```

`BASE_URL` is used by the API tests. `BASE_URL_UI` is the address the browser opens for the UI tests. Edit `.env` only if your test instance uses different addresses. Point the tests at a dedicated test instance: they create, update, and delete shopping carts.

Commit `.env.example` to Git and keep `.env` ignored. This file is separate from the `.env` in the upstream Toolshop repository.

### 4. Run the tests

Run from the root of `qa-toolshop`. On Windows, use `.\.venv\Scripts\python.exe` in place of `python` below. On macOS/Linux, keep the virtual environment activated.

```sh
python -m pytest -q                              # All tests
python -m pytest tests/api -q                    # API only
python -m pytest tests/ui -q                     # UI only
python -m pytest tests/ui -k search --headed     # Watch the search tests
python -m pytest tests/api/test_cart.py -q       # Cart API only
```

To stop Toolshop, run the following in the **upstream** `practice-software-testing` directory. This leaves named volumes in place.

```sh
docker compose -f docker-compose.prod.yml down
```

## Run API tests in Docker

Start and seed Toolshop as described above. Then, from the `qa-toolshop` root, run `docker network ls` to find the running Toolshop project's network. Replace `practice-software-testing_default` below if your network has a different name.

**Windows (PowerShell)**

```powershell
$env:TOOLSHOP_NETWORK = "practice-software-testing_default"
docker compose -f compose.test.yml run --build --rm api-tests
```

**macOS / Linux**

```sh
export TOOLSHOP_NETWORK=practice-software-testing_default
docker compose -f compose.test.yml run --build --rm api-tests
```

The test container joins Toolshop's existing network and reaches the API at `http://web`. No local Python environment or browser is needed for this run. The JUnit report is saved to `reports/api.xml`.

### Local load test (Locust)

Start the local Toolshop stack, then run these commands from the repository root in PowerShell:

```powershell
py -3.11 -m venv .venv-load
.\.venv-load\Scripts\python.exe -m pip install -r requirements-load.txt
New-Item -ItemType Directory -Force reports | Out-Null
.\.venv-load\Scripts\locust.exe -f load_tests/locustfile.py --host http://localhost:8091 --headless -u 5 -r 1 -t 60s --html reports/locust.html
```

Open `reports/locust.html` to review request counts, failures, and response-time percentiles for the catalog and product search. This is a local smoke run for the load scenario, not a capacity test or a CI gate.

## Continuous integration

The [GitHub Actions workflow](https://github.com/occamablade/qa-toolshop/actions/workflows/api.yml) runs both suites on push. The API and UI jobs run independently, each against its own freshly seeded Toolshop instance. The API job runs pytest in Docker; the UI job runs Playwright with Chromium on the runner.

To run a specific suite, open the workflow, click **Run workflow**, and select `all`, `api`, or `ui`.

On the workflow run's **Summary** page, open **Artifacts** to download the results:

- `api-test-report`: JUnit XML for the API suite.
- `ui-test-report`: JUnit XML for the UI suite and Playwright traces for failed browser tests, when available.

## Repository layout

```text
qa-toolshop/
├── .github/
│   └── workflows/
│       └── api.yml              # CI workflow with separate API and UI jobs
├── clients/                     # HTTP clients for the catalog and cart
├── pages/                       # Playwright Page Objects
├── schemas/                     # Pydantic response models
├── scripts/
│   └── start-toolshop.sh        # Starts Toolshop and seeds the test database in CI
├── tests/
│   ├── api/                     # API tests and pytest fixtures
│   ├── ui/                      # Browser tests
│   └── helpers.py               # Finds in-stock products across catalog pages
├── .dockerignore
├── .env.example                 # Local API and UI URLs
├── .gitignore
├── compose.test.yml             # Runs API tests on the Toolshop Docker network
├── Dockerfile                   # Builds the API test runner image
├── pytest.ini                   # pytest logging configuration
├── README.md
└── requirements.txt            # Python test dependencies
```

HTTP clients and Page Objects encapsulate interactions. The tests keep their assertions visible, and API responses are validated with strict Pydantic models where the tests rely on response types.
