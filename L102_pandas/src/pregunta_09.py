from pathlib import Path
import pandas as pd


def pregunta_09():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(data_file, sep="\t")
    df["year"] = df["c3"].astype(str).str[:4]
    return df