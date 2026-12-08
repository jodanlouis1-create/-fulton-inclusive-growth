# Fulton County Inclusive Growth Dashboard

Jodan Louis · CCIS 301 · Individual project

This capstone explores Mastercard Inclusive Growth Score (IGS) data for census tract `13121008203` in Fulton County, Georgia (2025, Urban-Rural benchmark). The dataset has 18 indicators across Place, Economy, and Community. The dashboard is not representative of the entire county.

## Project structure

```text
.github/workflows/phase3.yml   # automated quality checks
data/tract_metrics.csv        # aggregate source indicators
data/fulton.db                # generated locally, not committed
src/import_data.py            # CSV to SQLite
src/backend/main.py           # FastAPI and SQLite queries
src/frontend/dashboard.py    # Streamlit interface
src/frontend/helpers.py      # filters and data quality helpers
tests/                       # Pytest suite
docs/API.md                  # endpoint reference
docs/PHASE3_SETUP.md          # detailed setup and cloud design
docs/Final_Report.md         # Phase 3 report
```

## Setup and run locally

Use Python 3.11+ from the repository root. In Codespaces, open separate terminals for the API and dashboard.

```bash
pip install -r requirements.txt
python src/import_data.py
```

Import before creating reviews. Reimporting can be blocked by foreign-key restrictions if reviews already exist; back up the database first.

Terminal 1 (API):

```bash
export FULTON_API_KEY=$(python -c 'import secrets; print(secrets.token_hex(24))')
python -m uvicorn src.backend.main:app --host 0.0.0.0 --port 8000
```

Terminal 2 (dashboard):

```bash
python -m streamlit run src/frontend/dashboard.py --server.address 0.0.0.0 --server.port 8501
```

Open port 8000 with `/docs` for interactive API documentation. Open port 8501 for the dashboard. Keep forwarded ports private. Keep the API key in the environment, not in GitHub or screenshots.

## API reference

Base URL: `http://127.0.0.1:8000`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service check |
| GET | `/reports` | Source report metadata |
| GET | `/indicators` | Original indicators; optional `pillar` filter |
| GET | `/reviews` | List reviews |
| POST | `/reviews` | Create review (API key) |
| GET | `/reviews/{review_id}` | Read review |
| PUT | `/reviews/{review_id}` | Update review (API key) |
| DELETE | `/reviews/{review_id}` | Delete review (API key) |
| GET | `/cloud/source` | Temporary signed source URL (API key; bucket required) |

Example: `curl http://127.0.0.1:8000/health` returns `{"status":"ok"}`. Request `/indicators?pillar=Economy` to retrieve indicators filtered by pillar. To create a review, choose a real report ID, pillar and metric from `/indicators`, then use Swagger's POST operation with status `needs_context`, reason `limited_geography`, and the `x-api-key` header. Creation returns HTTP 201; missing keys return 403 and unknown or duplicate indicators return 409. Source values are read-only. Full CRUD applies to review records. See [API documentation](docs/API.md).

## Dashboard usage

Choose a pillar or search an indicator. Review the score chart, data completeness chart and filtered table. Download filtered data as CSV. Refresh data to request current API records. The ethical review table is separate from source scores.

## Ethics and data quality

Only aggregate data is used. No individual-level records are required. Missing values are not imputed as zero, scores are not recomputed, and geographic limitations are explicitly displayed. Review flags identify interpretation risks. Demographic reweighting was not performed because the dataset lacks representative group observations. See [final report](docs/Final_Report.md).

## Testing and CI

```bash
python -m pytest --cov=src.backend --cov=src.frontend.helpers --cov-report=term-missing --cov-fail-under=90
python -m flake8 src tests --statistics --count
```

Verified in Codespaces on December 8, 2026: five tests passed; coverage was 91.38% for the backend and frontend helper modules; Flake8 reported zero issues using the repository configuration. The first GitHub Actions quality-check run passed in 33 seconds. The workflow runs tests and linting on pushes and pull requests. Full Streamlit UI coverage and multiple successful runs are not yet established.

## Cloud and deployment

The current demo runs in Codespaces. To enable Google Cloud Storage, create a private bucket with public access prevention and uniform bucket-level access, upload the aggregate CSV as `tract_metrics.csv`, and configure Google Application Default Credentials with object-read and signing permissions. Set `FULTON_GCS_BUCKET` in the API environment. The protected `/cloud/source` endpoint generates a five-minute signed GET URL when configured. Never commit service credentials. The Google Cloud project exists, but billing activation blocked bucket creation and live verification.

Automated deployment is not configured. For future hosting, use a persistent SQLite volume or a managed database, authentication, HTTPS, and secret management. A Cloud Run instance's local storage is not persistent. For separately hosted Streamlit, set `FULTON_API_URL` to the backend URL. See [setup and deployment notes](docs/PHASE3_SETUP.md).

## Contribution

This is an individual capstone. I completed both backend and frontend roles, data import, testing, documentation, and presentation preparation.
