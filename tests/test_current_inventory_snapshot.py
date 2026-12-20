import hashlib
from pathlib import Path

import pandas as pd
import pytest

from modules.inventory_match import match_inventory


def test_current_real_inventory_snapshot():
    inventory = Path("data/raw/iccjet-aircraft-parts-stock.csv")
    candidates = Path("data/processed/cleaned_stock_candidates.csv")

    if not inventory.exists() or not candidates.exists():
        pytest.skip("Required real data files are missing.")

    assert hashlib.sha256(inventory.read_bytes()).hexdigest() == (
        "b83bbf97b9bbe2a801b3890237b19ef4c0ba087e9bd7ba0e8caef56fba005916"
    )

    assert hashlib.sha256(candidates.read_bytes()).hexdigest() == (
        "4a7091d772b7aebdee2aa2bc15d01b69174ba7d1c9238c3391ce6b8fcab3f66b"
    )

    inv = pd.read_csv(inventory, dtype=str, keep_default_na=False)
    cand = pd.read_csv(candidates, dtype=str, keep_default_na=False)

    assert len(inv) == 35212
    assert len(cand) == 21226

    inventory_ids = inv["part_number"].str.strip().str.upper()
    inventory_ids = inventory_ids[inventory_ids.ne("")]
    candidate_ids = cand["part_identifier"].str.strip().str.upper()

    assert int(candidate_ids.isin(inventory_ids).sum()) == 386

    matched = match_inventory(cand, inv)

    assert len(matched) == 386
    assert matched["part_identifier"].str.strip().str.upper().nunique() == 70
    assert int(matched["catalog_matched"].sum()) == 386
    assert int(matched["operational_stock_eligible"].sum()) == 257
    assert (~matched["optimization_ready"]).all()
    assert (matched["inventory_status"] == "supplier_listed_only").all()
