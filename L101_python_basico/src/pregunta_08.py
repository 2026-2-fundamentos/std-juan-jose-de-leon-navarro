from pathlib import Path
import pandas as pd


def pregunta_08():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    grouped = (
        df.groupby(1, sort=True)[0]
        .apply(lambda s: sorted({str(letter) for letter in s}))
    )
    return [(int(val), letters) for val, letters in grouped.items()]