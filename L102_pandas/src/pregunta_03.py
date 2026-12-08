from pathlib import Path
import pandas as pd


def pregunta_03():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(data_file, sep="\t")
    return df["c1"].value_counts().sort_index()