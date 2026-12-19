from pathlib import Path
import pandas as pd
import pytest

from modules.aerostock import load_sdr_data, analyze_parts
from modules.inventory_match import match_inventory
from modules.stock_logistics import recommend


# ==============================================================================
# 1. GERÇEK VERİ DOĞRULAMA TESTLERİ (Real Data Validation)
# ==============================================================================

def test_real_sdr_2026_schema_and_counts():
    """Gerçek data/raw/SDR-2026.csv dosyası üzerinde şema ve kayıt doğrulaması."""
    sdr_path = Path("data/raw/SDR-2026.csv")
    if not sdr_path.exists():
        pytest.skip("data/raw/SDR-2026.csv yerel ortamda bulunamadı")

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


# ==============================================================================
# 2. KONTROLLÜ BİRİM TEST GİRDİLERİ (Controlled Synthetic Unit Fixtures)
# Not: Bu bölümdeki girdiler gerçek ICCJET CSV satırları DEĞİLDİR; yalnızca
# inventory_match.py ve stock_logistics.py uç durum davranışlarını doğrular.
# ==============================================================================

def test_unit_fixture_inventory_match_duplicate_and_qty_behavior():
    """Kontrollü birim testi: tekrarlı satır çoğalması ve qty/condition filtresi eksikliği."""
    synthetic_candidates = pd.DataFrame({"part_identifier": ["DHE1141", "1317"]})
    synthetic_inventory = pd.DataFrame({
        "part_number": ["DHE1141", "1317", "1317", "1317"],
        "qty": ["1", "0", "-5", "CALL"],
        "condition": ["New", "As removed", "Beyond economical repair", "Inspected"],
    })

    matched = match_inventory(synthetic_candidates, synthetic_inventory)

    assert len(matched) == 4
    assert (matched["inventory_status"] == "supplier_listed_only").all()
    assert (~matched["optimization_ready"]).all()


def test_unit_fixture_stock_logistics_blocks_unverified_and_empty_data():
    """Kontrollü birim testi: doğrulanmamış talep ve boş envanter verisi blokajı."""
    unverified = recommend(
        pd.DataFrame(),
        part="N1262075",
        destination="JFK",
        quantity=1,
        as_of="2026-12-19T08:00:00Z",
        deadline="2026-12-20T08:00:00Z",
        demand_verified=False,
        currency="USD",
    )
    assert unverified["status"] == "blocked_unverified_demand"
    assert unverified["options"] == []

    empty_verified = recommend(
        pd.DataFrame(),
        part="N1262075",
        destination="JFK",
        quantity=1,
        as_of="2026-12-19T08:00:00Z",
        deadline="2026-12-20T08:00:00Z",
        demand_verified=True,
        currency="USD",
    )
    assert empty_verified["status"] == "blocked_no_inventory_transfer_data"


def test_unit_fixture_stock_logistics_positive_path_requires_manual_verification():
    """Kontrollü birim testi: tam kanıtlı pozitif senaryoda manuel onay zorunluluğu."""
    synthetic_options = pd.DataFrame([{
        "part_identifier": "N1262075",
        "origin": "ORD",
        "destination": "JFK",
        "available_quantity": 2,
        "arrival_utc": "2026-12-19T14:00:00Z",
        "inventory_as_of_utc": "2026-12-19T07:00:00Z",
        "valid_until_utc": "2026-12-19T18:00:00Z",
        "cost": 1250.0,
        "currency": "USD",
        "inventory_evidence": "ERP-SNAP-2026-12-19",
        "transfer_evidence": "AWB-QUOTE-8841",
        "cost_evidence": "VENDOR-QUOTE-991",
    }])

    res = recommend(
        synthetic_options,
        part="N1262075",
        destination="JFK",
        quantity=1,
        as_of="2026-12-19T08:00:00Z",
        deadline="2026-12-20T08:00:00Z",
        demand_verified=True,
        currency="USD",
    )
    assert res["status"] == "candidate_options_require_manual_verification"
    assert len(res["options"]) == 1