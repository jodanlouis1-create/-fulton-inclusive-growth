# Phase 2 - API Performance Report

Jodan Louis | CCIS-301 Advanced Programming | Individual project

For my Fulton County Inclusive Growth project, I measured how quickly the FastAPI backend responds when it retrieves records from SQLite. The dataset contains 18 Mastercard Inclusive Growth indicators from census tract 13121008203. I used Python's perf_counter and FastAPI TestClient to time requests locally, without needing cloud hosting. I tested four GET endpoints, performed five warm-up requests per endpoint, and then recorded 100 requests per endpoint before and after creating the pillar index. This produced 800 measured requests. All measured requests returned HTTP 200.

Before indexing, average response times were 0.432 ms for /health, 0.651 ms for /reports, 1.441 ms for /indicators, and 1.040 ms for /indicators?pillar=Economy. After indexing, the averages were 0.610, 0.758, 1.065, and 0.854 ms, respectively. For the filtered endpoint, median response time changed from 0.974 to 0.827 ms, while the 95th percentile changed from 1.395 to 1.064 ms. The filtered endpoint's average decreased by about 18 percent in this run.

The main optimization was the existing SQLite index on pillar and report_id, created by the backend's prepare function. SQLite's query plan confirmed that the filtered indicator lookup changed from a table scan to an indexed search. The API also uses parameterized queries and filters records in the database. These choices help avoid unnecessary work and keep query inputs separate from SQL instructions.

The results show that the local application responds quickly for this small dataset. However, some other endpoints became slightly slower, and the test order, operating system scheduling, and small sample of records can affect timings. TestClient includes application processing but excludes actual network latency. Therefore, the results do not prove production performance or a guaranteed speedup. Google Cloud Storage was not activated because of billing limitations. Future testing should include larger datasets, concurrent requests, and deployed network measurements before making stronger overall performance claims.
