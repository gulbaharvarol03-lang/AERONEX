# Preprocessing validation

Executed on all four uploaded real SDR CSV files. 253449 rows preserved; 251741 complete candidate identities; zero unparseable event or submission dates; 65 negative reporting lags; zero duplicate normalized report IDs; 253384 temporal eligible; 251685 recurrence eligible. No synthetic data. Eligibility is not identity verification or confirmed failure recurrence. Submission timestamp is a proxy for availability, not verified public release time. Raw and processed CSVs are not committed.

Run: `python core/preprocess.py data/SDR-2023.csv data/SDR-2024.csv data/SDR-2025.csv data/SDR-2026.csv --output processed_sdr.csv`.
