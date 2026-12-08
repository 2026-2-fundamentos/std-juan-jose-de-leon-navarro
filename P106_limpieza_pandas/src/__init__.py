from pathlib import Path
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

CITY_MAP = {
    "bogota": "Bogotá",
    "bogotá": "Bogotá",
    "medellin": "Medellín",
    "medellín": "Medellín",
    "sopo": "Sopó",
    "sopó": "Sopó",
    "tenjo": "Tenjo",
}


def find_input_file(data_dir: Path) -> Path:
    candidates = sorted(
        list(data_dir.glob("*.csv")) + list(data_dir.glob("*.csv.gz"))
    )
    if not candidates:
        raise FileNotFoundError(f"No se encontraron archivos CSV en {data_dir}")
    return candidates[0]


def clean_discount(series: pd.Series) -> pd.Series:
    if series.dtype == object or pd.api.types.is_string_dtype(series):
        cleaned = (
            series.astype(str)
            .str.strip()
            .str.replace("%", "", regex=False)
            .str.replace(",", ".", regex=False)
        )
        cleaned = cleaned.replace({"": None, "nan": None, "None": None})
        numeric = pd.to_numeric(cleaned, errors="coerce")
    else:
        numeric = pd.to_numeric(series, errors="coerce")

    # Si hay valores mayores a 1 (por ejemplo 10 o 25 en vez de 0.10 o 0.25), los pasa a proporción
    numeric = numeric.where(numeric <= 1, numeric / 100.0)
    return numeric.clip(lower=0.0, upper=1.0)


def main() -> None:
    activity_dir = Path(__file__).resolve().parent.parent
    data_dir = activity_dir / "data"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    input_path = find_input_file(data_dir)
    compression = "gzip" if input_path.suffix == ".gz" else None
    df = pd.read_csv(input_path, compression=compression)

    # Normaliza nombres de columnas por si traen mayúsculas, espacios o guiones
    df.columns = [col.strip().lower().replace(" ", "_").replace("-", "_") for col in df.columns]

    # Limpieza de texto y espacios múltiples en supplier
    if "supplier" in df.columns:
        df["supplier"] = (
            df["supplier"]
            .astype(str)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )

    # País filtrado a COL
    if "country" in df.columns:
        df["country"] = df["country"].astype(str).str.strip().str.upper()
        df = df[df["country"] == "COL"].copy()

    # Normalización y filtrado de ciudades válidas
    if "city" in df.columns:
        df["city"] = (
            df["city"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(CITY_MAP)
        )
        df = df[df["city"].isin({"Bogotá", "Medellín", "Sopó", "Tenjo"})].copy()

    # Formato de fecha YYYY-MM-DD
    if "purchase_date" in df.columns:
        parsed_dates = pd.to_datetime(df["purchase_date"], errors="coerce")
        df = df[parsed_dates.notna()].copy()
        df["purchase_date"] = parsed_dates.loc[df.index].dt.strftime("%Y-%m-%d")

    # Descuento entre 0 y 1
    if "discount" in df.columns:
        df["discount"] = clean_discount(df["discount"])

    # Peso no negativo
    if "weight" in df.columns:
        df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
        df = df[df["weight"].isna() | (df["weight"] >= 0)].copy()

    # Columnas numéricas adicionales si existen
    for col in ["amount", "units", "unit_price"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Limpieza básica de email
    if "contact_email" in df.columns:
        df["contact_email"] = df["contact_email"].astype(str).str.strip()

    # Asegura que existan y estén en el orden exacto esperado
    for col in EXPECTED_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA

    df = df[EXPECTED_COLUMNS].reset_index(drop=True)
    df.to_csv(submission_dir / "ventas.csv", index=False)


if __name__ == "__main__":
    main()