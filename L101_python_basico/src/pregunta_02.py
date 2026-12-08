from pathlib import Path
import pandas as pd


def pregunta_02():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")
    counts = df.iloc[:, 0].value_counts().sort_index()
    return [(str(letter), int(count)) for letter, count in counts.items()]
