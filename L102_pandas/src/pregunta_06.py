from pathlib import Path
import pandas as pd


def pregunta_06():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"
    df = pd.read_csv(data_file, sep="\t")
    tokens = {
        token.strip().upper()
        for cell in df["c4"].dropna().astype(str)
        for token in cell.split(",")
        if token.strip()
    }
    return sorted(tokens)
