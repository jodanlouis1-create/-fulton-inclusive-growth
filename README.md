# Fulton County Inclusive Growth Dashboard

Jodan Louis · CCIS 301 · Individual project

This dashboard will compare inclusion and growth in Fulton County tract 13121008203 using the 2025 Urban-Rural benchmark. I am responsible for planning, design, data entry, API development, dashboard development and testing.

## Planning files

- [Proposal](docs/proposal.md)
- [Architecture, data flow, API routes and database schema](diagrams/design.md)
- [Official Mastercard report](data/Inclusive_Growth_Score_13121008203.pdf)
- [All 18 indicators for the dashboard](data/tract_metrics.csv)
- [Pillar scores](data/pillar_scores.csv)
- [Six Community indicators](data/community_metrics.csv)
- src/ is reserved for the implementation. Peer reviews belong in docs/ once the assigned proposals are available.

## Setup

Open the Markdown files on GitHub to read the proposal and render the diagrams. Open the CSVs in a spreadsheet, importing tract_id as text. Percent values use percentage units (30.3 means 30.3%). Empty cells represent values unavailable on screen. The official report in data/ is the source for these tables.

## Milestones and planned GitHub Issues

1. Planning — verify the CSVs against the source and complete peer reviews.
2. Development — implement SQLite import, FastAPI routes and three Streamlit charts.
3. Finalization — test score gaps and missing values with GitHub Actions and release the dashboard.

Assign each issue to Jodan Louis.
