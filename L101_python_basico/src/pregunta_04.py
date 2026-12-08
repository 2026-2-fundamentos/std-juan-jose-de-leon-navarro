from pathlib import Path
import pandas as pd


def pregunta_04():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    # Extrae el mes de cadenas tipo YYYY-MM-DD o DD/MM/YYYY
    months = df.iloc[:, 2].astype(str).str.extract(r"(?:-|/)\s*(\d{1,2})\s*(?:-|/|$)")[0].str.zfill(2)
    counts = months.dropna().value_counts().sort_index()
    return [(str(month), int(count)) for month, count in counts.items()]