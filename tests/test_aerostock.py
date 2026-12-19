from pathlib import Path
import pandas as pd
import pytest
from modules.aerostock import analyze_parts

REAL_SDR_FIXTURE = Path("tests/fixtures/real_sdr_qa002.csv")
REAL_SDR_2026 = Path("data/raw/SDR-2026.csv")


def test_analyze_parts_real_faa_fixture():
    """Gercek FAA SDR-2023 fixture kayitlariyla analyze_parts dogrulamasi."""
    assert REAL_SDR_FIXTURE.exists(), "Gercek FAA fixture dosyasi bulunamadi."
    df = pd.read_csv(REAL_SDR_FIXTURE, dtype=str, keep_default_na=False)
    res = analyze_parts(df)
    summary = res["summary"]

    # real_sdr_qa002.csv: 11 gercek FAA kaydi
    # Gecerli PartNumber: N1262075, DHE1141, 5284, 62679000 (4 kayit)
    # Gecerli ComponentPartNumber: 38007081, 76217000 (2 kayit)
    # Her ikisi de dolu: 2023FA0000687 (62679000 + 76217000 -> 1 kayit)
    assert summary["total_rows"] == 11
    assert summary["part_present"] == 4
    assert summary["part_missing"] == 7
    assert summary["comp_present"] == 2
    assert summary["either_present"] == 5
    assert summary["both_present"] == 1
    assert summary["unique_parts"] == 4
    assert summary["model_col"] == "AircraftModel"
    assert not res["by_model_jasc"].empty
    assert len(res["by_model_jasc_component"]) == 2


def test_analyze_parts_real_faa_placeholders_treated_as_missing():
    """Gercek FAA SDR kayitlarindaki UNKNOWN, UKNKNOWN, UNKNOW, NOTREPORTED, UNK, UKN degerleri."""
    df = pd.read_csv(REAL_SDR_FIXTURE, dtype=str, keep_default_na=False)
    placeholder_only = df[
        df["PartNumber"].isin(["UNKNOWN", "UKNKNOWN", "NOTREPORTED", "UNKNOW"])
    ].copy()

    summary = analyze_parts(placeholder_only)["summary"]
    assert summary["total_rows"] == 5
    assert summary["part_present"] == 0
    assert summary["part_missing"] == 5
    assert summary["comp_present"] == 0
    assert summary["unique_parts"] == 0


def test_analyze_parts_real_sdr_2026_full():
    """Gercek 57.426 satirlik FAA SDR-2026.csv uzerinde tam parca analizi."""
    if not REAL_SDR_2026.exists():
        pytest.skip("Gercek data/raw/SDR-2026.csv dosyasi bulunamadi.")

    df = pd.read_csv(REAL_SDR_2026, dtype=str, keep_default_na=False)
    res = analyze_parts(df)
    summary = res["summary"]

    assert summary["total_rows"] == 57426
    assert summary["part_present"] > 20000
    assert summary["comp_present"] > 500
    assert summary["unique_parts"] > 10000
    assert not res["by_model_jasc"].empty


def test_analyze_parts_missing_required_columns_raises():
    """Eksik zorunlu sutun durumunda ValueError firlatilmasini dogrular (veri yok, sema kontrolu)."""
    df = pd.read_csv(REAL_SDR_FIXTURE, dtype=str, keep_default_na=False)[
        ["AircraftModel", "JASCCode"]
    ]
    with pytest.raises(ValueError):
        analyze_parts(df)