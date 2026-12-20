"""Shared cleaning rules for FAA SDR part identifiers.

The placeholder values below were observed in the real 2023-2026 FAA SDR
files. Matching is exact after trimming whitespace and uppercasing so that
valid part numbers containing similar letters are not silently discarded.
"""

import pandas as pd


PLACEHOLDER_IDENTIFIERS = frozenset({
    "", "N/A", "NA", "NAN", "NONE", "NULL",
    "UNKNOWN", "UNK", "UKN",
    "NOTREPORTED", "NOTENTERED", "NOTAVAILABLE", "NOTLISTED", "NOTREPORTE",
    "UKNKNOWN", "UNKNOW", "UNKOWN", "UKNOWN", "UNKNKOWN",
    "UNKNOWNUNKNOWN", "UNKNWON", "KUNKNOWN", "UKNKOWN", "UKNNOWN",
    "UNKJNOWN", "UNKNNOWN", "UNKNO", "UNKNONWN", "UNKNOWM",
    "UNKONWN", "UNNKNOWN", "UUNKNOWN",
})


def is_placeholder_identifier(value: object) -> bool:
    """Return whether a scalar is a known missing/placeholder identifier."""
    if pd.isna(value):
        return True
    return str(value).strip().upper() in PLACEHOLDER_IDENTIFIERS


def placeholder_mask(series: pd.Series) -> pd.Series:
    """Identify non-empty placeholder values without hiding blank source rows."""
    cleaned = series.astype("string").str.strip()
    normalized = cleaned.str.upper()
    return cleaned.notna() & cleaned.ne("") & normalized.isin(PLACEHOLDER_IDENTIFIERS)


def clean_part_identifier(series: pd.Series) -> pd.Series:
    """Strip identifiers and convert known placeholders to pandas NA."""
    cleaned = series.astype("string").str.strip()
    normalized = cleaned.str.upper()
    return cleaned.mask(cleaned.isna() | normalized.isin(PLACEHOLDER_IDENTIFIERS))
