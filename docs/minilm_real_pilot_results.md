# MiniLM real FAA pilot — 19 December 2026

Evidence: https://github.com/gulbaharvarol03-lang/AERONEX/actions/runs/50535492252
Workflow commit: 93f1d9df14a647dc23e6b65facfa18822c56fc88. Job 155931337466 succeeded. Aggregate artifact 17329055540.

## Sources
| Year | Rows | SHA-256 |
|---|---:|---|
| 2023 | 62691 | c69fb743a24512fa08d568fb9e88a998a8a13387735fd4f761ed32d1067404ef |
| 2024 | 66082 | 9004ac7663c395679b5e7e7b08cbdffd78d7a23b8fb257eedf6f53340ffac6ba |
| 2025 | 67655 | b66cd12ec29fe0420fd5fb76435d865ef2195637c41ba9837021d3f30278e4a4 |
| 2026 | 57661 | 43c3b46014c64df884970aa1dbdf793de1050c87e364033fb8ed645b4c41241b |

Total 254089. FAA public downloads; no synthetic records. 2026 is a new partial snapshot, not the team's previous frozen corpus. Pilot sampled 80 identity keys with random_state=42; 1209 joined records, 395 historical pairs. Word TF-IDF fitted on pre-2024 submissions in pilot; historical candidate selection uses same identity/JASC and strictly earlier event/submission with 365-day lookback. MiniLM rescored these selected pairs. Hybrid equal weighting of word score and semantic cosine clipped to [0,1].

| Year | Pairs | Word mean | MiniLM mean | Hybrid mean | Word median | MiniLM median | Hybrid median |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2024 | 96 | .3706549903 | .5515487149 | .4611018526 | .3406095803 | .5460143685 | .4417918473 |
| 2025 | 158 | .5482423658 | .6588471703 | .6035447681 | .5734753907 | .6806893647 | .6187012792 |
| 2026 | 141 | .4765933014 | .6097937357 | .5431935186 | .4650786519 | .6230950356 | .5522986054 |

Counts >= .70: word 76, semantic 125, hybrid 91. Pearson correlations: word/semantic .7801231179, word/hybrid .9571821158, semantic/hybrid .9278301450.

Environment: Python 3.11.18, sentence-transformers 5.7.0, transformers 5.27.1, sklearn 1.9.1, pandas 2.3.3, numpy 2.4.6. Model sentence-transformers/all-MiniLM-L6-v2, revision not captured (null).

## Limits
Exploratory same-pair score comparison, not independent semantic retrieval or accuracy validation. No expert labels, precision, recall, F1, calibrated threshold or proof of model superiority. Hybrid correlation is partly mechanical. Pilot differs from earlier 426-pair pilot; do not combine their results or substitute new snapshot for integrated QA baseline. Model revision should be pinned and captured for replication. Submission timestamp is an availability proxy. No operational maintenance decision. Only aggregate artifact retained by workflow. No merge or deploy.
