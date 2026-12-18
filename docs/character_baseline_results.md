# Character TF-IDF pilot comparison

Executed locally on the existing 1,442-report real FAA pilot and 426 existing word-TFIDF selected pairs. Character TF-IDF fitted on 282 reports with available_at_utc before 2024-01-01 UTC, analyzer=char, ngram_range=(3,5), min_df=3, max_features=80000, sublinear_tf=True, float32, default L2 normalization. Pair scores computed by sparse row dot product. All pair IDs resolved. No synthetic data.

| Submission year | Pairs | Word mean | Character mean | Character median |
|---|---:|---:|---:|---:|
|2024|211|0.454581|0.402978|0.352358|
|2025|111|0.568491|0.521290|0.448161|
|2026|104|0.543599|0.479725|0.444555|

Pearson correlation across pairs: 0.9559889713. Existing word scores were reused, not independently rerun. Character scores are newly computed. This is conditional pair rescoring, not independent retrieval evaluation, accuracy, expert validation or transformer inference. The pilot training filter uses availability only; exact eligibility parity with the word baseline must be checked before a controlled comparison. Sentence Transformers remains unavailable locally. Raw data and output CSV were not committed.
