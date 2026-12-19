import hashlib
from pathlib import Path
import pandas as pd

SERVICEABLE_CONDITIONS = {
    "NEW",
    "INSPECTED",
    "OVERHAULED",
    "REPAIRED",
    "TESTED",
    "SERVICEABLE",
}


def match_inventory(candidates: pd.DataFrame, inventory: pd.DataFrame) -> pd.DataFrame:
    required = {"part_number", "qty", "condition"}
    if not required.issubset(inventory.columns):
        raise ValueError("Missing inventory columns")
    if "part_identifier" not in candidates:
        raise ValueError("Missing candidate identifier")

    inv = inventory.copy()
    c = candidates.copy()

    inv["_norm_part"] = inv["part_number"].astype("string").str.strip().str.upper()
    c["_norm_part"] = c["part_identifier"].astype("string").str.strip().str.upper()

    inv = inv[inv["_norm_part"].notna() & inv["_norm_part"].ne("")]
    c = c[c["_norm_part"].notna() & c["_norm_part"].ne("")]

    # Tedarikci envanterindeki tekrarli kayit sayisini gorunur kil (bagimsiz stok kaynagi varsayma)
    inv["supplier_listing_count"] = inv.groupby("_norm_part")["_norm_part"].transform("count")

    # 1. Katman: Katalog eslesmesi (yalnizca parca numarasi dizesi eslesmesi)
    result = c.merge(inv, on="_norm_part", how="inner").drop(columns=["_norm_part"])

    # 2. Katman: Sayisal miktar ve servis verilebilirlik kontrolleri
    numeric_qty = pd.to_numeric(result["qty"], errors="coerce")
    norm_cond = result["condition"].astype("string").str.strip().str.upper()

    result["numeric_qty"] = numeric_qty
    result["has_positive_qty"] = numeric_qty.notna() & numeric_qty.gt(0)
    result["is_serviceable_condition"] = norm_cond.isin(SERVICEABLE_CONDITIONS)

    # Katalog eslesmesi ile operasyonel stok uygunlugunun kesin ayrimi
    result["catalog_matched"] = True
    result["inventory_status"] = "supplier_listed_only"
    result["operational_stock_eligible"] = (
        result["has_positive_qty"] & result["is_serviceable_condition"]
    )
    # Uretici/CAGE/ucak modeli ve airworthiness sertifikasi (Form 8130-3) dogrulanmadan False kalir
    result["optimization_ready"] = False
    return result


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("candidates")
    p.add_argument("inventory")
    p.add_argument("output")
    a = p.parse_args()
    c = pd.read_csv(a.candidates, dtype=str, keep_default_na=False)
    i = pd.read_csv(a.inventory, dtype=str, keep_default_na=False)
    r = match_inventory(c, i)
    r.to_csv(a.output, index=False)
    print("inventory_sha256", hashlib.sha256(Path(a.inventory).read_bytes()).hexdigest())
    print(
        "inventory_rows",
        len(i),
        "candidate_rows",
        len(c),
        "catalog_matched_rows",
        len(r),
        "operational_stock_eligible",
        int(r["operational_stock_eligible"].sum()),
        "optimization_ready",
        int(r["optimization_ready"].sum()),
    )
