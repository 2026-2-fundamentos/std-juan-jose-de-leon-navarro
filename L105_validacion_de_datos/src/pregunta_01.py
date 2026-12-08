import json
import math
from pathlib import Path
import re
import pandas as pd

REQUIRED_COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _normalize_col(col: str) -> str:
    cleaned = str(col).lstrip("\ufeff").strip().lower()
    return re.sub(r"\s+", "_", cleaned)


def _is_missing(val) -> bool:
    if val is None or pd.isna(val):
        return True
    text = str(val)
    return text.strip() == "" or text.strip().upper() == "N/A"


def _is_positive_int_value(val) -> bool:
    if isinstance(val, bool):
        return False
    if isinstance(val, int):
        return val > 0
    if isinstance(val, float):
        return math.isfinite(val) and val.is_integer() and val > 0
    text = str(val).strip()
    if re.fullmatch(r"[+-]?\d+", text):
        return int(text) > 0
    if re.fullmatch(r"[+-]?\d+\.0+", text):
        num = float(text)
        return math.isfinite(num) and num > 0
    return False


def main():
    base_dir = Path(__file__).resolve().parents[1]
    data_file = base_dir / "data" / "ventas.csv.gz"
    report_file = base_dir / "submission" / "data_quality_report.json"
    report_file.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(
        data_file,
        compression="gzip",
        dtype=str,
        keep_default_na=False,
    )

    normalized_cols = [_normalize_col(col) for col in df.columns]
    df.columns = normalized_cols

    required_set = set(REQUIRED_COLUMNS)
    actual_set = set(normalized_cols)

    missing_required_columns = sorted(required_set - actual_set)
    unexpected_columns = sorted(actual_set - required_set)

    row_count = int(len(df))
    column_count = int(len(df.columns))

    duplicate_row_count = int(df.duplicated(keep="first").sum())

    if "supplier_id" in df.columns:
        id_counts = df["supplier_id"].value_counts()
        duplicated_ids = set(id_counts[id_counts > 1].index)
        duplicate_supplier_id_row_count = int(
            df["supplier_id"].isin(duplicated_ids).sum()
        )
    else:
        duplicate_supplier_id_row_count = 0

    missing_value_count_by_column = {
        col: int(sum(_is_missing(v) for v in df[col]))
        for col in df.columns
    }

    if "contact_email" in df.columns:
        invalid_email_count = int(
            sum(
                not EMAIL_PATTERN.match(str(v).strip())
                for v in df["contact_email"]
            )
        )
    else:
        invalid_email_count = 0

    if "units" in df.columns:
        invalid_unit_count = 0
        for v in df["units"]:
            if _is_missing(v):
                continue
            text = str(v).strip()
            try:
                num = float(text)
            except ValueError:
                continue
            if math.isfinite(num) and not _is_positive_int_value(text):
                invalid_unit_count += 1
    else:
        invalid_unit_count = 0

    if "country" in df.columns:
        country_values = sorted({str(v) for v in df["country"]})
    else:
        country_values = []

    report = {
        "row_count": row_count,
        "column_count": column_count,
        "missing_required_columns": missing_required_columns,
        "unexpected_columns": unexpected_columns,
        "duplicate_row_count": duplicate_row_count,
        "duplicate_supplier_id_row_count": duplicate_supplier_id_row_count,
        "missing_value_count_by_column": missing_value_count_by_column,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": country_values,
    }

    report_file.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return report