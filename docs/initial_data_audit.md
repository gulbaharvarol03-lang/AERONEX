# Initial SDR data audit

Source: four user-supplied SDR CSV files; provenance asserted as FAA, not independently checksum-verified. 76 columns each. Counts: 2023 62691; 2024 66082; 2025 67655; 2026 57021 (difficulty dates through Dec 15). Total 253449. No exact duplicates or duplicate OperatorControlNumber after trimming and normalizing missing markers. No synthetic records.

Missing markers: blank, UNKNOWN, UNK, N/A, NONE. Nonmissing: RegistryNNumber 252070; AircraftSerialNumber 252771; Discrepancy and JASCCode 253449 each; PartNumber 91025; ComponentPartNumber 2842; either part field 92505. Grouping complete make/serial/registration yields 251741 records, 14341 groups, 10273 groups with multiple reports; 40413 make/serial/registration/JASC groups with multiple reports. These are candidate identities and recurrence signals, not validated aircraft or confirmed repeat failures. Raw registration grouping shows 661 registrations with multiple serial strings.

Calendar-day submission minus difficulty date: median 3, mean 15.43; 65 negative; 42029 greater than 30 days. Exclude unresolved negative lags from temporal evaluation; use submission availability cutoff. No inference of actual failure probability from report counts alone. 2026 is partial and subject to reporting lag. Inventory, costs and capacity absent. No synthetic data without explicit approval.

Proposed split: 2023 development, 2024 validation, 2025 retrospective test, 2026 additional temporal evaluation; account for reporting delays and revisions. Raw files not committed. No model trained yet.
