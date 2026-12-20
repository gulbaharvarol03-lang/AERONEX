# AeroSlot fixture provenance

On 2026-12-19, the local BTS December 2025 ZIP was read in chunks using pandas, selecting the exact columns used by tests/test_aeroslot.py. Filtering FlightDate=2025-12-01 and Tail_Number=188NV returned six flights. Both fixture rows were found: TYS–PIE scheduled 0630, actual 0618, delay -12, arrival 0808, elapsed 110; PIE–TYS scheduled 0901, actual 0900, delay -1, arrival 1039, elapsed 99. Both cancellation and diversion flags were zero. The numeric formatting differs from the inline fixture but values agree. Observed interval: 52 minutes. The two rows are real selected observations, not generated flights. This check establishes fixture provenance, not a fresh execution of the unit test or operational maintenance suitability.

Source: https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip
