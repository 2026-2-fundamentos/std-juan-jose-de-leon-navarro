from pathlib import Path
import pandas as pd


def pregunta_09():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    counts = {}
    for cell in df.iloc[:, 4].dropna():
        for item in str(cell).split(","):
            item = item.strip()
            if ":" in item:
                key = item.split(":", 1)[0].strip()
                counts[key] = counts.get(key, 0) + 1

    return {key: int(counts[key]) for key in sorted(counts)}
