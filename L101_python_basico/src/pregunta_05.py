from pathlib import Path
import pandas as pd


def pregunta_05():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")
    grouped = df.groupby(0, sort=True)[1].agg(["max", "min"])
    return [
        (str(letter), int(row["max"]), int(row["min"]))
        for letter, row in grouped.iterrows()
    ]