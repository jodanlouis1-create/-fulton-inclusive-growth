# Fulton County Inclusive Growth Dashboard
## Capstone Project Final Report — Phase 3
Jodan Louis | CCIS 301 | Individual project

## Project overview

For my capstone, I built a dashboard that explores the 2025 Mastercard Inclusive Growth Score data for Fulton County census tract 13121008203. The project focuses on 18 indicators across the Place, Economy, and Community pillars. My goal was to make this data easier to access and understand without changing the original scores. I completed the backend and frontend responsibilities as an individual project.

## Technical implementation

The application uses FastAPI to retrieve data from SQLite and Streamlit to display charts, search results, filters, and downloadable records. The API supports creating, reading, updating, and deleting separate ethical review records. Google Cloud Storage code supports temporary signed source links, but billing prevented live configuration. GitHub Actions automatically ran the quality checks after my commit. Five tests passed, backend and dashboard helper coverage reached 91.38%, and Flake8 reported zero issues under the project configuration.

## Ethical data practices

Privacy was important for this project. The source contains aggregate census tract indicators rather than individual records. I kept the analysis at the tract level and did not add names, addresses, or personal identifiers. The review system uses predefined statuses and reasons instead of unrestricted comments, which reduces the chance of storing personal information. Protected API operations require a key, and the cloud design uses temporary signed links rather than making source files publicly accessible through a bucket.

Fairness is another concern because the dataset covers only one census tract. A single tract cannot represent every neighborhood in Fulton County, and the dashboard displays a warning explaining that limitation. It identifies the benchmark and preserves the indicator values. Different indicators can have different units, so the score chart uses reported scores instead of combining incompatible measurements. Missing values are not replaced with zero. A separate completeness chart makes missing information visible, and review labels can flag missing values, benchmark concerns, or limited geography. These steps reduce misleading interpretation without changing the original source.

I did not apply demographic reweighting because this dataset does not contain representative individual or group observations needed to calculate defensible weights. I did not claim that a demographic group experienced better or worse outcomes based on these records. A stronger fairness analysis would require additional tracts, population information, and consistent benchmarks. Those data could support comparisons across communities and help evaluate whether conclusions change after weighting.

Transparency means users should understand what the dashboard shows and what it cannot establish. I included the year, tract identifier, and original data source in the application. The review records remain separate from official scores so users can distinguish interpretation from source measurements. These safeguards address bias risk, but they do not prove demographic fairness or eliminate all potential bias.

## Challenges and next steps

One challenge was connecting the separate application components. I used Codespaces to run the API and dashboard together and verified that the dashboard loaded all 18 indicators. Cloud billing remains a limitation, and automated deployment is unfinished. The completed local demonstration and automated checks show the main workflow. Next steps include live cloud verification and broader dashboard testing and additional data sources.

Source: Mastercard Inclusive Growth Score, 2025, tract 13121008203 (Urban-Rural benchmark).

Repository: https://github.com/jodanlouis1-create/-fulton-inclusive-growth
