from pathlib import Path
import pandas as pd


def pregunta_12():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    totals = {}
    for _, row in df.iterrows():
        letter = str(row.iloc[0])
        metrics_raw = row.iloc[4]
        row_sum = 0

        if pd.notna(metrics_raw) and str(metrics_raw).strip():
            for item in str(metrics_raw).split(","):
                item = item.strip()
                if ":" in item:
                    _, val_str = item.split(":", 1)
                    row_sum += int(val_str.strip())

        totals[letter] = totals.get(letter, 0) + row_sum

    return {letter: int(totals[letter]) for letter in sorted(totals)}
