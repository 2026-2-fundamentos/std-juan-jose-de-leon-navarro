from pathlib import Path
import pandas as pd


def pregunta_01():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")
    return int(df.iloc[:, 1].sum())