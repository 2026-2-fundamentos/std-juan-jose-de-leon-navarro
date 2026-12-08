from pathlib import Path
import re
import unicodedata
import pandas as pd

OUTPUT_COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]

TEXT_COLS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]


def _strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def _clean_text(value, remove_accents: bool = True, keep_dots: bool = False) -> str:
    if pd.isna(value):
        return ""
    text = str(value).strip().lower()
    if remove_accents:
        text = _strip_accents(text)
    if keep_dots:
        text = re.sub(r"[-_]+", " ", text)
    else:
        text = re.sub(r"[-_.]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_date_series(series: pd.Series) -> pd.Series:
    as_str = series.astype(str).str.strip()
    parsed = pd.to_datetime(as_str, format="%d/%m/%Y", errors="coerce")
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y"):
        parsed = parsed.fillna(pd.to_datetime(as_str, format=fmt, errors="coerce"))
    return parsed


def _parse_amount(value) -> int | None:
    if pd.isna(value):
        return None
    text = str(value).strip()
    if not text:
        return None
    cleaned = re.sub(r"[^\d.,-]", "", text)
    if re.search(r",\d{1,2}$", cleaned) and "." in cleaned:
        cleaned = cleaned.replace(".", "").split(",", 1)[0]
    elif re.search(r",\d{1,2}$", cleaned):
        cleaned = cleaned.split(",", 1)[0].replace(",", "")
    else:
        cleaned = cleaned.replace(",", "")
    if re.fullmatch(r"[+-]?\d+\.\d+", cleaned):
        num = float(cleaned)
        if not num.is_integer():
            return None
        return int(num)
    if re.fullmatch(r"[+-]?\d+", cleaned):
        return int(cleaned)
    return None


def pregunta_01():
    base_dir = Path(__file__).resolve().parents[1]
    data_file = base_dir / "data" / "solicitudes_de_credito.csv.gz"
    output_file = base_dir / "submission" / "solicitudes_de_credito.csv"
    output_file.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_file, sep=";", compression="gzip")

    # Eliminar columna de índice si existe
    unnamed_cols = [c for c in df.columns if str(c).startswith("Unnamed:") or str(c) == ""]
    if unnamed_cols:
        df = df.drop(columns=unnamed_cols)

    # Normalizar nombres de columnas
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df[OUTPUT_COLUMNS].copy()

    # Limpiar columnas de texto
    for col in TEXT_COLS:
        keep_dots = col in {"barrio", "línea_credito"}
        df[col] = df[col].apply(lambda v: _clean_text(v, remove_accents=True, keep_dots=keep_dots))

    # Ajustes puntuales en barrio y línea_credito según convenciones del dataset
    df["barrio"] = df["barrio"].replace(
        {
            "san javier no. 1": "san javier no.1",
            "san javier no 1": "san javier no.1",
        }
    )
    df["línea_credito"] = df["línea_credito"].replace(
        {
            "empresarial ed": "empresarial ed.",
            "juridica y cap semilla": "juridica y cap.semilla",
            "juridica y cap. semilla": "juridica y cap.semilla",
        }
    )

    # Reemplazar textos vacíos en campos obligatorios por NA para descartar incompletos
    for col in ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]:
        df.loc[df[col] == "", col] = pd.NA

    # Limpiar estrato y comuna_ciudadano
    df["estrato"] = pd.to_numeric(
        df["estrato"].astype(str).str.strip().str.replace(r"[^\d.-]", "", regex=True),
        errors="coerce",
    )
    df["comuna_ciudadano"] = pd.to_numeric(
        df["comuna_ciudadano"].astype(str).str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA}),
        errors="coerce",
    )

    # Parsear fechas a YYYY-MM-DD
    parsed_dates = _parse_date_series(df["fecha_de_beneficio"])
    df["fecha_de_beneficio"] = parsed_dates.dt.strftime("%Y-%m-%d")

    # Limpiar monto_del_credito a entero
    df["monto_del_credito"] = df["monto_del_credito"].apply(_parse_amount)

    # Eliminar filas incompletas (excepto comuna_ciudadano)
    required_non_null = [c for c in OUTPUT_COLUMNS if c != "comuna_ciudadano"]
    df = df.dropna(subset=required_non_null).copy()

    # Convertir tipos numéricos finales
    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)
    df["comuna_ciudadano"] = df["comuna_ciudadano"].apply(
        lambda v: int(v) if pd.notna(v) else pd.NA
    )

    # Eliminar duplicados exactos
    df = df.drop_duplicates().reset_index(drop=True)

    df.to_csv(output_file, sep=";", index=False)