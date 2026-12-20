from pathlib import Path
import pandas as pd

from modules.part_identifiers import clean_part_identifier, placeholder_mask


def load_sdr_data(csv_path: str | Path) -> pd.DataFrame:
    """Load FAA SDR CSV data and normalize column names."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"SDR veri dosyası bulunamadı: {path}")

    df = pd.read_csv(path, dtype=str, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    return df


def _clean_series(series: pd.Series) -> pd.Series:
    """Strip whitespace and convert empty/placeholder strings to NA."""
    cleaned = series.astype("string").str.strip()
    cleaned = cleaned.replace(
        {"": pd.NA, "nan": pd.NA, "None": pd.NA, "N/A": pd.NA, "UNKNOWN": pd.NA}
    )
    return cleaned


def _find_col(df: pd.DataFrame, candidates: list[str]) -> str | None:
    """Find the first matching column name (case-insensitive)."""
    lower_map = {c.strip().lower(): c for c in df.columns}
    if len(lower_map) != len(df.columns):
        raise ValueError("Ambiguous duplicate column names")
    for name in candidates:
        if name.lower() in lower_map:
            return lower_map[name.lower()]
    return None


def analyze_parts(df: pd.DataFrame) -> dict:
    """Inspect PartNumber and ComponentPartNumber completeness and group separately by model & JASC."""
    part_col = _find_col(df, ["PartNumber", "PART_NUMBER", "PART_NO"])
    comp_col = _find_col(df, ["ComponentPartNumber", "COMPONENT_PART_NUMBER", "COMP_PART_NO"])
    model_col = _find_col(df, ["AircraftModel", "Model", "MODEL", "ACFT_MODEL"])
    jasc_col = _find_col(df, ["JASCCode", "JASC_CODE", "JASC"])

    if not part_col and not comp_col:
        raise ValueError("PartNumber veya ComponentPartNumber sütunu bulunamadı.")

    total_rows = len(df)
    empty_identifiers = pd.Series([pd.NA] * total_rows, index=df.index, dtype="string")
    raw_part_s = df[part_col].astype("string").str.strip() if part_col else empty_identifiers
    raw_comp_s = df[comp_col].astype("string").str.strip() if comp_col else empty_identifiers
    part_s = clean_part_identifier(raw_part_s)
    comp_s = clean_part_identifier(raw_comp_s)
    part_placeholder_mask = placeholder_mask(raw_part_s)
    comp_placeholder_mask = placeholder_mask(raw_comp_s)

    part_present = part_s.notna()
    comp_present = comp_s.notna()
    either_present = part_present | comp_present
    both_present = part_present & comp_present

    summary = {
        "total_rows": int(total_rows),
        "part_col": part_col,
        "comp_col": comp_col,
        "model_col": model_col,
        "jasc_col": jasc_col,
        "part_present": int(part_present.sum()),
        "part_missing": int((~part_present).sum()),
        "part_pct": round(float(part_present.mean() * 100), 2) if total_rows else 0.0,
        "comp_present": int(comp_present.sum()),
        "comp_missing": int((~comp_present).sum()),
        "comp_pct": round(float(comp_present.mean() * 100), 2) if total_rows else 0.0,
        "either_present": int(either_present.sum()),
        "both_present": int(both_present.sum()),
        "unique_parts": int(part_s.dropna().nunique()),
        "unique_components": int(comp_s.dropna().nunique()),
    }

    work = df.copy()
    work["_part"] = part_s
    work["_comp"] = comp_s
    work["_model"] = _clean_series(df[model_col]) if model_col else pd.NA
    work["_jasc"] = _clean_series(df[jasc_col]) if jasc_col else pd.NA

    grouped_part = (
        work.dropna(subset=["_part"])
        .groupby(["_model", "_jasc", "_part"], dropna=False)
        .size()
        .reset_index(name="sdr_record_count")
        .sort_values("sdr_record_count", ascending=False)
        .rename(columns={"_model": "model", "_jasc": "jasc_code", "_part": "part_number"})
    )

    grouped_comp = (
        work.dropna(subset=["_comp"])
        .groupby(["_model", "_jasc", "_comp"], dropna=False)
        .size()
        .reset_index(name="sdr_record_count")
        .sort_values("sdr_record_count", ascending=False)
        .rename(
            columns={
                "_model": "model",
                "_jasc": "jasc_code",
                "_comp": "component_part_number",
            }
        )
    )

    def placeholder_audit(raw: pd.Series, mask: pd.Series) -> dict:
        counts = raw[mask].str.upper().value_counts()
        return {
            "rows": int(mask.sum()),
            "values": {str(k): int(v) for k, v in sorted(counts.items())},
        }

    return {
        "summary": summary,
        "by_model_jasc": grouped_part,
        "by_model_jasc_component": grouped_comp,
        "filter_audit": {
            "part": placeholder_audit(raw_part_s, part_placeholder_mask),
            "component": placeholder_audit(raw_comp_s, comp_placeholder_mask),
        },
    }


if __name__ == "__main__":
    raw_dir = Path("data/raw")
    candidates = sorted(p for p in raw_dir.glob("*.csv") if "2025_12" not in p.name)
    if not candidates:
        print("data/raw/ altında FAA SDR CSV dosyası bulunamadı. Lütfen data/README.md üzerinden ekleyin.")
    else:
        target = candidates[0]
        print(f"İncelenen dosya: {target}")
        result = analyze_parts(load_sdr_data(target))
        print("=== AEROSTOCK Parça Analiz Özeti ===")
        for k, v in result["summary"].items():
            print(f"{k}: {v}")
        print("\nEn sık geçen ilk 5 (model, JASC, parça) kombinasyonu:")
        print(result["by_model_jasc"].head(5).to_string(index=False))
        print("\nEn sık geçen ilk 5 (model, JASC, bileşen parça) kombinasyonu:")
        print(result["by_model_jasc_component"].head(5).to_string(index=False))