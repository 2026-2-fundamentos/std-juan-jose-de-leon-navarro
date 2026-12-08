from pathlib import Path
import pandas as pd


def pregunta_08():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(data_file, sep="\t")
    df["suma"] = df["c0"] + df["c2"]
    return df