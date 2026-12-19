# Full corpus AeroRepeat results

Executed local cached sparse TF-IDF analysis on 251685 eligible reports from the existing 253449-row FAA snapshot. All 103104 aircraft/system groups completed; SQLite transactions committed batches of 500 groups. Output has 68837 unique query IDs (primary key), 5824 scores >=0.70.

| Submission year | Count | Mean | Median |
|---|---:|---:|---:|
|2024|23390|0.271263|0.212321|
|2025|24211|0.292400|0.218740|
|2026|21236|0.297725|0.219234|

Used the previously saved word TF-IDF sparse matrix and aligned index, chronological training cutoff 2024-01-01, same aircraft/system and strictly earlier availability/event, 365-day event window. Local cached runner is distinct from repository repeat_checkpoint.py; exact CLI parity and independent full-output temporal audit remain pending. No synthetic data. Scores are exploratory similarity, not confirmed recurrence or accuracy. 2026 is partial. Raw data and output not committed.
