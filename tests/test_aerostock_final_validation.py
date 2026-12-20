import hashlib
from pathlib import Path
import pandas as pd
import pytest

from modules.aerostock import load_sdr_data, analyze_parts
from modules.inventory_match import match_inventory
from modules.stock_logistics import recommend


def _find_iccjet_csv() -> Path | None:
    raw_dir = Path("data/raw")
    if not raw_dir.exists():
        return None
    for p in sorted(raw_dir.glob("*.csv")):
        name = p.name.lower()
        if "iccjet" in name or "inventory" in name or "stock" in name and "candidate" not in name:
            return p
    return None


def test_real_sdr_2026_schema_and_counts():
    """Gercek data/raw/SDR-2026.csv dosyasi uzerinde sema ve kayit dogrulamasi."""
    sdr_path = Path("data/raw/SDR-2026.csv")
    if not sdr_path.exists():
        pytest.skip("Gercek data/raw/SDR-2026.csv yerel ortamda bulunamadi (eksik veri).")

    df = load_sdr_data(sdr_path)
    res = analyze_parts(df)
    summary = res["summary"]

    assert summary["total_rows"] >= 57021
    assert summary["part_col"] == "PartNumber"
    assert summary["comp_col"] == "ComponentPartNumber"
    assert summary["model_col"] == "AircraftModel"
    assert summary["jasc_col"] == "JASCCode"
    assert summary["part_present"] > 0
    assert summary["comp_present"] > 0


def test_real_iccjet_and_candidates_inventory_match():
    """Gercek ICCJET (35.212 satir) ve full_stock_candidates (21.416 satir) bagimsiz dogrulamasi."""
    iccjet_path = _find_iccjet_csv()
    candidates_path = Path("data/raw/full_stock_candidates.csv")

    if iccjet_path is None or not candidates_path.exists():
        pytest.skip(
            "Gercek ICCJET veya full_stock_candidates CSV dosyasi data/raw/ altinda bulunamadi (eksik test)."
        )

    inv_sha = hashlib.sha256(iccjet_path.read_bytes()).hexdigest()
    assert inv_sha == "b83bbf97b9bbe2a801b3890237b19ef4c0ba087e9bd7ba0e8caef56fba005916"

    inv_df = pd.read_csv(iccjet_path, dtype=str, keep_default_na=False)
    cand_df = pd.read_csv(candidates_path, dtype=str, keep_default_na=False)

    assert len(inv_df) == 35212
    assert len(cand_df) == 21416

    matched = match_inventory(cand_df, inv_df)

    # Katalog eslesmesi (384 satir, 70 benzersiz parca) ile operasyonel uygunluk (256 satir) ayrimi
    assert len(matched) == 384
    assert matched["part_identifier"].str.strip().str.upper().nunique() == 70
    assert int(matched["catalog_matched"].sum()) == 384
    assert int(matched["operational_stock_eligible"].sum()) == 256
    assert (~matched["optimization_ready"]).all()
    assert (matched["inventory_status"] == "supplier_listed_only").all()


def test_real_logistics_transfer_dataset():
    """Gercek operasyonel lojistik/transfer veri seti testi (gercek veri yoksa eksik test olarak atlanir)."""
    logistics_path = Path("data/raw/real_logistics_options.csv")
    if not logistics_path.exists():
        pytest.skip(
            "Gercek operasyonel lojistik/transfer veri seti mevcut degil (eksik test - sentetik veri yasak)."
        )

    options_df = pd.read_csv(logistics_path)
    res = recommend(
        options_df,
        part=str(options_df.iloc[0]["part_identifier"]),
        destination=str(options_df.iloc[0]["destination"]),
        quantity=1,
        as_of=str(options_df.iloc[0]["inventory_as_of_utc"]),
        deadline=str(options_df.iloc[0]["arrival_utc"]),
        demand_verified=True,
        currency=str(options_df.iloc[0]["currency"]),
    )
    assert res["status"] in {
        "candidate_options_require_manual_verification",
        "no_documented_feasible_option",
    }
