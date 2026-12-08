from pathlib import Path
import pandas as pd


def pregunta_06():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    pairs = []
    for cell in df.iloc[:, 4].dropna():
        for item in str(cell).split(","):
            item = item.strip()
            if ":" in item:
                key, val = item.split(":", 1)
                pairs.append((key.strip(), int(val.strip())))

    pairs_df = pd.DataFrame(pairs, columns=["key", "val"])
    grouped = pairs_df.groupby("key", sort=True)["val"].agg(["min", "max"])
    return [
        (str(key), int(row["min"]), int(row["max"]))
        for key, row in grouped.iterrows()
    ]