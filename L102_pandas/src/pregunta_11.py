from pathlib import Path
import pandas as pd


def pregunta_11():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"
    df = pd.read_csv(data_file, sep="\t")
    grouped = (
        df.groupby("c0")["c4"]
        .apply(lambda s: ",".join(sorted(str(x).strip() for x in s if str(x).strip())))
        .reset_index()
        .sort_values("c0")
        .reset_index(drop=True)
    )
    return grouped[["c0", "c4"]]
