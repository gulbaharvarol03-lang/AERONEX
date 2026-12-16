# AeroRepeat TF-IDF pilot

80 candidate aircraft identity groups sampled with pandas random_state=42 from distinct make/serial/registration strings (missing strings filled empty for sampling only). All 1442 source rows for selected groups retained; recurrence eligibility applied afterward. TF-IDF fitted on submissions before 2024, word unigrams/bigrams, min_df=3, max_features=80000. Same aircraft/system candidates, strictly earlier submission and event dates, 365-day event lookback. Sparse block multiplication in batches of 128.

| Submission year | Queries with candidates | Mean top cosine | Median | >=0.70 |
|---|---:|---:|---:|---:|
|2024|211|0.454581|0.418985|28|
|2025|111|0.568491|0.541304|35|
|2026|104|0.543599|0.520606|30|

426 queries with candidates, 93 above exploratory threshold. No synthetic records. Full corpus execution timed out; pilot is not representative or a final independent test. No expert relevance labels; no precision/recall/F1 or failure prediction claim. Later-year pilot results already inspected, so reserve a separate untouched evaluation subset for final assessment. Submission time is only a proxy for availability.
