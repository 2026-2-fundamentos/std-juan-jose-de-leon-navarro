from pathlib import Path
import pandas as pd


def pregunta_13():
    root = Path(__file__).resolve().parents[1]
    tbl0 = pd.read_csv(root / "data" / "tbl0.tsv", sep="\t")
    tbl2 = pd.read_csv(root / "data" / "tbl2.tsv", sep="\t")
    merged = pd.merge(tbl0, tbl2, on="c0")
    return merged.groupby("c1")["c5b"].sum().sort_index()