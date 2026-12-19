from pathlib import Path

import pandas as pd
import pytest

from modules.aerorepeat import analyze
from modules.aerostock import analyze_parts
from modules.part_identifiers import PLACEHOLDER_IDENTIFIERS
from modules.stock_link import link


FIXTURES = Path(__file__).parent / "fixtures"


def test_qa002_aerostock_real_sdr_subset_filters_only_placeholders():
    # Real rows selected from SDR-2023.full.csv; source rows are in the fixture.
    frame = pd.read_csv(FIXTURES / "real_sdr_qa002.csv", dtype=str, keep_default_na=False)
    result = analyze_parts(frame)

    assert result["filter_audit"]["part"]["rows"] == 5
    assert result["filter_audit"]["component"]["rows"] == 3
    part_values = set(result["by_model_jasc"].part_number)
    component_values = set(result["by_model_jasc_component"].component_part_number)
    assert {"N1262075", "DHE1141", "5284", "62679000"} <= part_values
    assert {"38007081", "76217000"} <= component_values
    assert not {str(value).upper() for value in part_values} & PLACEHOLDER_IDENTIFIERS
    assert not {str(value).upper() for value in component_values} & PLACEHOLDER_IDENTIFIERS


def test_qa002_stock_link_real_pairs_keep_valid_identifiers():
    # Real processed-SDR reports and real AeroRepeat pairs; no generated records.
    reports = pd.read_csv(FIXTURES / "real_reports_qa002.csv", dtype=str, keep_default_na=False)
    pairs = pd.read_csv(FIXTURES / "real_pairs_qa002.csv", dtype=str, keep_default_na=False)
    result = link(reports, pairs)

    assert result.attrs["filtered_placeholder_rows"] == 4
    assert set(result.part_identifier) == {
        "N1262075", "DHE1141", "41310204", "38007081", "62679000", "76217000"
    }
    assert not {str(value).upper() for value in result.part_identifier} & PLACEHOLDER_IDENTIFIERS


def test_qa005_empty_and_header_only_real_schema_inputs(tmp_path):
    empty = tmp_path / "empty.csv"
    empty.write_bytes(b"")
    cases = [
        (empty, "boş"),
        (FIXTURES / "real_processed_header_qa005.csv", "yalnızca başlık"),
        (FIXTURES / "real_raw_header_qa005.csv", "kolonlar eksik"),
    ]
    for path, expected in cases:
        with pytest.raises(ValueError) as error:
            analyze(path)
        message = str(error.value)
        assert expected in message
        assert "Traceback" not in message
