from pathlib import Path
import sqlite3
import pandas as pd


EXPECTED_COLUMNS = [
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

VALID_CITIES = {"Bogotá", "Medellín", "Sopó", "Tenjo"}

CITY_MAP = {
    "bogota": "Bogotá",
    "bogotá": "Bogotá",
    "medellin": "Medellín",
    "medellín": "Medellín",
    "sopo": "Sopó",
    "sopó": "Sopó",
    "tenjo": "Tenjo",
}


def resolve_activity_dir() -> Path:
    cwd = Path.cwd().resolve()
    if (cwd / "data").exists() or (cwd / "tests").exists():
        return cwd
    script_parent = Path(__file__).resolve().parent.parent if "__file__" in globals() else cwd
    if (script_parent / "data").exists() or (script_parent / "tests").exists():
        return script_parent
    return cwd


def load_raw_data(data_dir: Path) -> pd.DataFrame:
    db_files = sorted(
        list(data_dir.glob("*.db"))
        + list(data_dir.glob("*.sqlite"))
        + list(data_dir.glob("*.sqlite3"))
    )
    if db_files:
        conn = sqlite3.connect(db_files[0])
        try:
            tables = [
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                ).fetchall()
            ]
            for table in tables:
                df = pd.read_sql_query(f'SELECT * FROM "{table}"', conn)
                cols = {c.strip().lower().replace(" ", "_").replace("-", "_") for c in df.columns}
                if {"supplier", "city", "country"} & cols or "purchase_date" in cols:
                    return df
            if tables:
                return pd.read_sql_query(f'SELECT * FROM "{tables[0]}"', conn)
        finally:
            conn.close()

    csv_files = sorted(list(data_dir.glob("*.csv")) + list(data_dir.glob("*.csv.gz")))
    if csv_files:
        compression = "gzip" if csv_files[0].suffix == ".gz" else None
        return pd.read_csv(csv_files[0], compression=compression)

    raise FileNotFoundError(f"No se encontraron fuentes de datos en {data_dir}")


def clean_discount(series: pd.Series) -> pd.Series:
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace("%", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    cleaned = cleaned.replace({"": None, "nan": None, "None": None, "null": None, "<NA>": None})
    numeric = pd.to_numeric(cleaned, errors="coerce")
    numeric = numeric.where(numeric <= 1, numeric / 100.0)
    return numeric.clip(lower=0.0, upper=1.0)


def main() -> None:
    activity_dir = resolve_activity_dir()
    data_dir = activity_dir / "data"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = load_raw_data(data_dir)
    df.columns = [
        col.strip().lower().replace(" ", "_").replace("-", "_")
        for col in df.columns
    ]

    for col in EXPECTED_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    df["supplier"] = (
        df["supplier"]
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    df.loc[df["supplier"].isin({"", "nan", "None", "<NA>"}), "supplier"] = pd.NA
    df = df[df["supplier"].notna()].copy()

    df["country"] = df["country"].astype(str).str.strip().str.upper()
    df = df[df["country"] == "COL"].copy()

    df["city"] = (
        df["city"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(CITY_MAP)
    )
    df = df[df["city"].isin(VALID_CITIES)].copy()

    parsed_dates = pd.to_datetime(
        df["purchase_date"].astype(str).str.strip(),
        errors="coerce",
    )
    df = df[parsed_dates.notna()].copy()
    df["purchase_date"] = parsed_dates.loc[df.index].dt.strftime("%Y-%m-%d")

    df["discount"] = clean_discount(df["discount"])

    df["weight"] = pd.to_numeric(
        df["weight"].astype(str).str.strip().str.replace(",", ".", regex=False),
        errors="coerce",
    )
    df = df[df["weight"].isna() | (df["weight"] >= 0)].copy()

    for col in ["amount", "units", "unit_price"]:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.strip().str.replace(",", ".", regex=False),
            errors="coerce",
        )

    df["contact_email"] = df["contact_email"].astype(str).str.strip()
    df.loc[df["contact_email"].isin({"", "nan", "None", "<NA>"}), "contact_email"] = pd.NA

    df = df[EXPECTED_COLUMNS].reset_index(drop=True)
    df.to_csv(submission_dir / "ventas.csv", index=False)


if __name__ == "__main__":
    main()