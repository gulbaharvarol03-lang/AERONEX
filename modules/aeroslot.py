"""
AEROSLOT: BTS On-Time Performance verisinden uçak bazlı
ardışık uçuş ve yerde kalış (ground time / turnaround) analizi.
"""

from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = [
    "FL_DATE",
    "TAIL_NUM",
    "ORIGIN",
    "DEST",
    "CRS_DEP_TIME",
    "DEP_TIME",
    "CRS_ARR_TIME",
    "ARR_TIME",
    "CANCELLED",
    "DIVERTED",
]


def _hhmm_to_minutes(series: pd.Series) -> pd.Series:
    """HHMM formatındaki saati (ör. 1435 -> 875 dk) dakikaya çevirir."""
    numeric = pd.to_numeric(series, errors="coerce")
    hours = (numeric // 100).clip(lower=0, upper=24)
    minutes = (numeric % 100).clip(lower=0, upper=59)
    return hours * 60 + minutes


def load_flights(csv_path: str | Path) -> pd.DataFrame:
    """Ham BTS CSV dosyasını yükler ve temel temizliği yapar."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Veri dosyası bulunamadı: {path}")

    df = pd.read_csv(path, usecols=lambda c: c in REQUIRED_COLUMNS, low_memory=False)
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Eksik sütunlar var: {missing}")

    # İptal edilen ve yönlendirilen uçuşları çıkar
    df = df[(df["CANCELLED"] == 0) & (df["DIVERTED"] == 0)].copy()

    # Kuyruk numarası veya kalkış/varış saati boş olanları temizle
    df["TAIL_NUM"] = df["TAIL_NUM"].astype(str).str.strip()
    df = df[df["TAIL_NUM"].ne("") & df["TAIL_NUM"].ne("nan")]
    df = df.dropna(subset=["FL_DATE", "DEP_TIME", "ARR_TIME", "ORIGIN", "DEST"])

    # Tarih + saat -> tam timestamp
    base_date = pd.to_datetime(df["FL_DATE"], errors="coerce")
    dep_min = _hhmm_to_minutes(df["DEP_TIME"])
    arr_min = _hhmm_to_minutes(df["ARR_TIME"])

    df["dep_dt"] = base_date + pd.to_timedelta(dep_min, unit="m")
    df["arr_dt"] = base_date + pd.to_timedelta(arr_min, unit="m")

    # Gece yarısını geçen uçuşlarda varış ertesi güne sarkıyorsa +1 gün ekle
    overnight_mask = df["arr_dt"] < df["dep_dt"]
    df.loc[overnight_mask, "arr_dt"] += pd.Timedelta(days=1)

    return df.dropna(subset=["dep_dt", "arr_dt"]).reset_index(drop=True)


def compute_turnarounds(df: pd.DataFrame) -> pd.DataFrame:
    """Aynı uçak (TAIL_NUM) için ardışık uçuşlar arası yerde kalış süresini hesaplar."""
    ordered = df.sort_values(["TAIL_NUM", "dep_dt"]).reset_index(drop=True)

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
    raw_file = Path("data/raw/2025_12.csv")
    flights = load_flights(raw_file)
    pairs = compute_turnarounds(flights)
    summary = summarize_turnarounds(pairs)

    print("=== AEROSLOT Analiz Özeti (Aralık 2025) ===")
    for k, v in summary.items():
        print(f"{k}: {v}")

    print("\nİlk 5 ardışık uçuş örneği:")
    cols = ["TAIL_NUM", "ORIGIN", "DEST", "prev_arr_dt", "dep_dt", "ground_time_min"]
    print(pairs[cols].head(5).to_string(index=False))


if __name__ == "__main__":
    main()
