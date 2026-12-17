import pandas as pd
from modules.aeroslot import compute_turnarounds, summarize_turnarounds


def test_compute_turnarounds_basic():
    df = pd.DataFrame(
        [
            {
                "TAIL_NUM": "N101NN",
                "ORIGIN": "JFK",
                "DEST": "ORD",
                "dep_dt": pd.Timestamp("2025-12-01 08:00:00"),
                "arr_dt": pd.Timestamp("2025-12-01 10:00:00"),
            },
            {
                "TAIL_NUM": "N101NN",
                "ORIGIN": "ORD",
                "DEST": "LAX",
                "dep_dt": pd.Timestamp("2025-12-01 11:30:00"),
                "arr_dt": pd.Timestamp("2025-12-01 14:00:00"),
            },
        ]
    )

    pairs = compute_turnarounds(df)
    summary = summarize_turnarounds(pairs)

    assert len(pairs) == 1
    assert pairs.loc[0, "ground_time_min"] == 90.0
    assert summary["unique_aircraft"] == 1
    assert summary["mean_ground_min"] == 90.0