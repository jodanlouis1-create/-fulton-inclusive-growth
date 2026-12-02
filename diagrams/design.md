# System architecture
```mermaid
flowchart TD
    U[Reader] --> UI[Streamlit dashboard]
    UI -->|Requests scores| API[FastAPI]
    J[Project owner] -->|Imports checked data| API
    J -->|Archives source report| GCS[Google Cloud Storage]
    API -->|Stores and queries observations| DB[(SQLite)]
    DB -->|Rows| API
    API -->|JSON| UI
```

# Data flow
```mermaid
flowchart TD
    A[Mastercard tract report] --> B[Archive original report]
    A --> C[Transcribe scores into CSV]
    C --> D{Entries match report?}
    D -->|No| C
    D -->|Yes| E[Import values and missing fields]
    E --> F[(SQLite)]
    F --> G[Filter by report and pillar]
    G --> H[Streamlit charts and source table]
```

## Planned routes

| Route | Purpose |
|---|---|
| POST /reports | Import validated rows and source metadata |
| GET /reports/{id}/pillars | Read pillar scores |
| GET /reports/{id}/indicators | Read indicator values, units and scores |

## Planned SQLite tables

| Table | Fields and relationships |
|---|---|
| reports | id (primary key), tract_id, year, benchmark, source_file. Unique tract/year/benchmark. |
| pillars | report_id (foreign key), pillar, inclusion, growth, score. The report and pillar form the primary key. |
| indicators | report_id, pillar, metric, category, unit, tract_value, benchmark_value, score. Each row references its parent pillar. The report, pillar and metric form the primary key. |
