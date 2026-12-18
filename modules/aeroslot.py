"""AeroSlot: observed ground intervals, not approved maintenance windows."""
from pathlib import Path
import argparse
import json
from zoneinfo import ZoneInfo
import pandas as pd

REQUIRED_COLUMNS = ["FL_DATE","TAIL_NUM","ORIGIN","DEST","CRS_DEP_TIME",
                    "DEP_TIME","ARR_TIME","DEP_DELAY","ACTUAL_ELAPSED_TIME",
                    "CANCELLED","DIVERTED"]

def _hhmm_to_minutes(series):
    n = pd.to_numeric(series, errors="coerce")
    valid = n.between(0, 2359) & (n % 100 < 60) & (n % 1 == 0)
    return ((n // 100) * 60 + n % 100).where(valid | n.eq(2400))

def _utc(local, airports, zones):
    result = pd.Series(pd.NaT, index=local.index, dtype="datetime64[ns, UTC]")
    for airport, idx in airports.groupby(airports).groups.items():
        zone = zones.get(airport)
        if zone:
            result.loc[idx] = local.loc[idx].dt.tz_localize(
                ZoneInfo(zone), ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    return result

def load_flights(csv_path, timezone_path):
    """Require documented airport/IANA timezone mapping; never guess unknown zones."""
    aliases = {"FlightDate":"FL_DATE","Tail_Number":"TAIL_NUM","Origin":"ORIGIN","Dest":"DEST","CRSDepTime":"CRS_DEP_TIME","DepTime":"DEP_TIME","ArrTime":"ARR_TIME","DepDelay":"DEP_DELAY","ActualElapsedTime":"ACTUAL_ELAPSED_TIME","Cancelled":"CANCELLED","Diverted":"DIVERTED"}
    df = pd.read_csv(csv_path, usecols=lambda c: c in REQUIRED_COLUMNS or c in aliases, low_memory=False)
    df = df.rename(columns=aliases)
    if df.columns.duplicated().any():
        raise ValueError("Ambiguous duplicate BTS column aliases")
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing BTS columns: {sorted(missing)}")
    mapping = pd.read_csv(timezone_path, dtype=str).dropna(subset=["airport","timezone"])
    mapping["airport"] = mapping["airport"].str.strip().str.upper()
    if mapping.groupby("airport")["timezone"].nunique().gt(1).any():
        raise ValueError("Conflicting airport timezone mapping")
    zones = dict(zip(mapping.airport, mapping.timezone))
    for zone in set(zones.values()):
        ZoneInfo(zone)
    audit = {"raw_rows": len(df)}
    df = df.loc[(df.CANCELLED == 0) & (df.DIVERTED == 0)].copy()
    audit["completed_rows"] = len(df)
    for col in ["TAIL_NUM","ORIGIN","DEST"]:
        df[col] = df[col].astype("string").str.strip().str.upper().replace("", pd.NA)
    df = df.dropna(subset=["TAIL_NUM","ORIGIN","DEST"]).drop_duplicates()
    audit["identified_deduplicated_rows"] = len(df)
    date = pd.to_datetime(df.FL_DATE, errors="coerce").dt.normalize()
    scheduled = _hhmm_to_minutes(df.CRS_DEP_TIME)
    actual = _hhmm_to_minutes(df.DEP_TIME)
    arrival = _hhmm_to_minutes(df.ARR_TIME)
    delay = pd.to_numeric(df.DEP_DELAY, errors="coerce")
    elapsed = pd.to_numeric(df.ACTUAL_ELAPSED_TIME, errors="coerce")
    local_sched = date + pd.to_timedelta(scheduled, unit="m")
    local_dep = local_sched + pd.to_timedelta(delay.where(delay.abs() <= 10080), unit="m")
    # Reconstruct departure date from scheduled local time and signed delay.
    # Reject mismatches instead of silently correcting source records.
    clock = local_dep.dt.hour * 60 + local_dep.dt.minute
    local_dep = local_dep.where(clock.eq(actual % 1440))
    df["dep_dt"] = _utc(local_dep, df.ORIGIN, zones)
    df["arr_dt"] = df.dep_dt + pd.to_timedelta(elapsed.where(elapsed.between(1, 1440)), unit="m")
    arrival_ok = pd.Series(False, index=df.index)
    for airport, idx in df.DEST.groupby(df.DEST).groups.items():
        if airport in zones:
            local_arr = df.loc[idx,"arr_dt"].dt.tz_convert(ZoneInfo(zones[airport]))
            clock = local_arr.dt.hour * 60 + local_arr.dt.minute
            arrival_ok.loc[idx] = clock.eq(arrival.loc[idx] % 1440)
    df["arr_dt"] = df.arr_dt.where(arrival_ok)
    # Retain invalid-time rows with known tail as a conservative barrier:
    # exclude their entire aircraft history from this analysis.
    bad = df.dep_dt.isna() | df.arr_dt.isna()
    audit["invalid_time_rows"] = int(bad.sum())
    df = df.loc[~df.TAIL_NUM.isin(df.loc[bad,"TAIL_NUM"])].copy()
    audit["eligible_rows"] = len(df)
    df = df.reset_index(drop=True)
    df.attrs["audit"] = audit
    return df

def compute_turnarounds(df: pd.DataFrame) -> pd.DataFrame:
    """Aynı uçak (TAIL_NUM) için ardışık uçuşlar arası yerde kalış süresini hesaplar."""
    ordered = df.sort_values(["TAIL_NUM", "dep_dt"]).reset_index(drop=True)
    # Ambiguous simultaneous departures or overlapping flights invalidate a tail history.
    prior_max = ordered.groupby("TAIL_NUM")["arr_dt"].transform(lambda s: s.cummax().shift())
    bad = ordered.duplicated(["TAIL_NUM","dep_dt"], keep=False) | (ordered.dep_dt < prior_max)
    ordered = ordered.loc[~ordered.TAIL_NUM.isin(ordered.loc[bad,"TAIL_NUM"])].copy()

    ordered["prev_dest"] = ordered.groupby("TAIL_NUM")["DEST"].shift(1)
    ordered["prev_arr_dt"] = ordered.groupby("TAIL_NUM")["arr_dt"].shift(1)

    # Sadece bir önceki iniş havalimanı ile sonraki kalkış havalimanı eşleşen ardışık çiftleri al
    pairs = ordered[
        ordered["prev_arr_dt"].notna() & (ordered["prev_dest"] == ordered["ORIGIN"])
    ].copy()

    pairs["ground_time_min"] = (
        (pairs["dep_dt"] - pairs["prev_arr_dt"]).dt.total_seconds() / 60.0
    )

    # Mantıksız negatif süreleri ayıkla
    pairs = pairs[pairs["ground_time_min"] >= 0].reset_index(drop=True)
    return pairs


def summarize_turnarounds(pairs: pd.DataFrame) -> dict:
    """Özet istatistikler döndürür."""
    if pairs.empty:
        return {
            "pair_count": 0,
            "unique_aircraft": 0,
            "mean_ground_min": None,
            "median_ground_min": None,
            "min_ground_min": None,
            "max_ground_min": None,
        }

    return {
        "pair_count": int(len(pairs)),
        "unique_aircraft": int(pairs["TAIL_NUM"].nunique()),
        "mean_ground_min": round(float(pairs["ground_time_min"].mean()), 2),
        "median_ground_min": round(float(pairs["ground_time_min"].median()), 2),
        "min_ground_min": round(float(pairs["ground_time_min"].min()), 2),
        "max_ground_min": round(float(pairs["ground_time_min"].max()), 2),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--timezones", required=True, type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    flights = load_flights(args.csv, args.timezones)
    pairs = compute_turnarounds(flights)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pairs.to_csv(args.output, index=False)
    report = {**flights.attrs["audit"], **summarize_turnarounds(pairs)}
    args.output.with_suffix(".audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
