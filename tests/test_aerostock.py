import pandas as pd
import pytest
from modules.aerostock import analyze_parts


def test_analyze_parts_basic():
    df = pd.DataFrame({
        "PartNumber": ["PN-100", "PN-100", None, "  "],
        "ComponentPartNumber": [None, "CP-1", "CP-2", None],
        "AircraftModel": ["737-800", "737-800", "A320", "A320"],
        "JASCCode": ["2700", "2700", "3200", "3200"],
    })
    res = analyze_parts(df)
    summary = res["summary"]
    assert summary["total_rows"] == 4
    assert summary["part_present"] == 2
    assert summary["part_missing"] == 2
    assert summary["comp_present"] == 2
    assert summary["either_present"] == 3
    assert summary["both_present"] == 1
    assert summary["model_col"] == "AircraftModel"
    assert res["by_model_jasc"].iloc[0]["sdr_record_count"] == 2
    assert len(res["by_model_jasc_component"]) == 2


def test_analyze_parts_placeholders_treated_as_missing():
    df = pd.DataFrame({
        "PartNumber": ["N/A", "UNKNOWN", "nan", "None", "PN-1"],
        "ComponentPartNumber": ["", " ", None, "N/A", None],
        "AircraftModel": ["A321"] * 5,
        "JASCCode": ["5520"] * 5,
    })
    summary = analyze_parts(df)["summary"]
    assert summary["part_present"] == 1
    assert summary["part_missing"] == 4
    assert summary["comp_present"] == 0
    assert summary["unique_parts"] == 1


def test_analyze_parts_empty_dataframe():
    df = pd.DataFrame({
        "PartNumber": pd.Series(dtype="string"),
        "ComponentPartNumber": pd.Series(dtype="string"),
        "AircraftModel": pd.Series(dtype="string"),
        "JASCCode": pd.Series(dtype="string"),
    })
    res = analyze_parts(df)
    assert res["summary"]["total_rows"] == 0
    assert res["summary"]["part_pct"] == 0.0
    assert res["by_model_jasc"].empty
    assert res["by_model_jasc_component"].empty


def test_analyze_parts_missing_required_columns_raises():
    df = pd.DataFrame({"AircraftModel": ["737-800"], "JASCCode": ["3350"]})
    with pytest.raises(ValueError):
        analyze_parts(df)