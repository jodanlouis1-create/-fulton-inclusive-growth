# Fulton Inclusive Growth API

Base URL for local demo: `http://127.0.0.1:8000`. Interactive docs: `/docs`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Service response |
| GET | /reports | Source report metadata |
| GET | /indicators | Read original indicators; optional `pillar` query |
| GET | /reviews | List review records |
| POST | /reviews | Create review (API key) |
| GET | /reviews/{id} | Read review |
| PUT | /reviews/{id} | Replace review (API key) |
| DELETE | /reviews/{id} | Delete review (API key) |
| GET | /cloud/source | Get temporary source link (API key) |

Official source indicators remain read-only; full CRUD is on the ethical review
records. Read `/indicators` to obtain actual report ID, pillar and metric names.
Example request body (illustrative metric name, replace with a real metric):

```json
{"report_id": 1, "pillar": "Place", "metric": "Example metric",
 "status": "needs_context", "reason": "limited_geography"}
```

Set `x-api-key` to the private API key for protected endpoints. Creation returns
201 and a review object with its ID. Error codes include 403 for missing or
invalid key, 404 for missing record, 409 for duplicate or unknown indicator,
422 for invalid input and 503 for missing database or cloud configuration.
