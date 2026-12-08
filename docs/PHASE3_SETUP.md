# Phase 3 setup — Fulton County Inclusive Growth

Keep the existing repository, `src/import_data.py` and `data/tract_metrics.csv`.
Run commands from the repository root in a GitHub Codespace using Python 3.11+.

```bash
pip install -r requirements.txt
python src/import_data.py
python -m pytest --cov=src.backend --cov=src.frontend.helpers --cov-report=term-missing --cov-fail-under=90
flake8 src/backend src/frontend tests
```

Import once before creating reviews; the original importer replaces indicators,
so reimporting while review records exist can trigger foreign-key restrictions.
Back up the database before importing again. The source CSV stays unchanged.

## Run the app

In terminal 1:

```bash
export FULTON_API_KEY=$(python -c 'import secrets; print(secrets.token_hex(24))')
python -m uvicorn src.backend.main:app --host 0.0.0.0 --port 8000
```

Open port 8000 and add `/docs` for Swagger API documentation. Keep the key private.
In terminal 2:

```bash
python -m streamlit run src/frontend/dashboard.py --server.address 0.0.0.0 --server.port 8501
```

Open port 8501 in Codespaces. Choose a pillar, search for a metric, inspect
indicator scores and completeness, and export the filtered records. The backend
reads the local SQLite file; the dashboard requests fresh data on reruns.
Keep both forwarded ports private for development.

## Google Cloud Storage (not yet configured)

Create a private bucket with public access prevention and uniform bucket-level
access. Upload only the aggregate `data/tract_metrics.csv` as `tract_metrics.csv`.
Configure Google Application Default Credentials with an identity authorized to
read that object and sign URLs. Use a signing-capable service account identity
or a securely stored development credential outside the repository. Never commit
credentials. Set `FULTON_GCS_BUCKET` to the bucket name in the API environment.
`GET /cloud/source` requires the API key and returns a five-minute signed URL.
Test the signed link yourself before claiming cloud functionality.

## CI/CD

The included GitHub Actions workflow runs the backend and frontend-helper tests
and flake8 on pushes and pull requests. Automated deployment is not configured.
For the demo, running locally in Codespaces is an option. For production, use
persistent storage for SQLite, authenticated access, HTTPS, and secret management;
Cloud Run's local filesystem is not persistent. Do not claim deployment until
it is actually configured and verified.

## Ethics

The dashboard uses aggregate census-tract records; individual-level data should
not be uploaded. Keep source scores unmodified; flag limited geography,
benchmark concerns or missing values using the review API. The dashboard excludes
missing scores from score plots and reports completeness separately. Do not treat
one tract as representative of the county or infer individual characteristics.
These are transparency and bias-risk safeguards, not measured demographic
reweighting or evidence of improved fairness. Additional representative data
would be necessary to evaluate group disparities or validate a reweighting method.
