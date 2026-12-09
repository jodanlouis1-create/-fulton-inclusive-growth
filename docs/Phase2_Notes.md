# Phase 2 submission notes
Jodan Louis | CCIS-301 | Individual project

This archive combines the previously prepared Phase 3 source files and saved source CSV with a standalone SQLite importer, Phase 2 performance benchmark and report. The importer was recreated from the saved CSV schema for reproducibility; it is not a copy of the current private repository importer. No changes to the existing FastAPI or Streamlit files were needed for the local benchmark. The repository link is https://github.com/jodanlouis1-create/-fulton-inclusive-growth.

- Backend: GET endpoints for reports and indicators; CRUD for review records; signed GET source URL integration code. Live Google Cloud Storage was not configured due to billing, and a cloud upload endpoint is not implemented. Automated deployment is not configured.
- Testing: original Codespaces evidence shows five tests passed, 91.38% combined backend/helper coverage (93/103 backend statements covered, about 90.3%), and zero flake8 findings. A local recheck of the recovered source also passed all five tests, with 91% backend and 92% combined coverage. Flake8 was not installed in the recheck environment; the original screenshot is the evidence for linting.
- Dashboard: saved screenshots from the existing Streamlit demonstration. Tests cover data filtering and chart preparation, not full interactive UI rendering.
- Performance: run `python -m src.benchmark_api` from the repository root. It uses a temporary database and saves `docs/performance_results.csv`. The report describes the local measurements, not a deployed network test.
- GitHub: existing repository contains the application; upload the new benchmark and report files to the repository to bring its documentation up to date. Repository access has not been independently verified.
