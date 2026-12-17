# Toolshop QA Automation

Automated API and browser tests for [Toolshop Sprint 5](https://github.com/testsmith-io/practice-software-testing), a practice e-commerce application. The suite covers the product catalog, search, and shopping cart. This repository contains the tests; Toolshop runs separately.

**Stack:** Python 3.11 · pytest · requests · Pydantic v2 · Playwright

## Test coverage

| Suite | Scenarios |
| :--- | :--- |
| [API: catalog](tests/api/test_products.py) | Product list and response types; product details match the catalog; missing product returns `404`; pagination has no duplicate or overlapping IDs; search returns relevant results or an empty list. |
| [API: cart](tests/api/test_cart.py) | Create a cart; add an in-stock item; update and read back quantity; reject out-of-range quantities without adding an item; remove one of two items; delete a cart and verify it is no longer available. |
| [UI: catalog](tests/ui/test_product.py) | Search by name and open a matching product; handle no results; reset search; sort by descending price. |
| [UI: cart](tests/ui/test_product.py) | Add and remove items; recalculate a line total; preserve items and updated quantity after reload; remove one item while keeping the other. |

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

## Repository layout

```text
qa-toolshop/
├── clients/          # HTTP clients for the catalog and cart
├── pages/            # Playwright Page Objects
├── schemas/          # Pydantic response models
├── tests/
│   ├── api/          # API tests and fixtures
│   ├── ui/           # Browser tests
│   └── helpers.py    # Finds available products across catalog pages
├── pytest.ini        # pytest logging configuration
└── requirements.txt
```

HTTP clients and Page Objects encapsulate interactions. The tests keep their assertions visible, and API responses are validated with strict Pydantic models where the tests rely on response types.
