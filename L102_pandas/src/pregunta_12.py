from pathlib import Path
import pandas as pd


def pregunta_12():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl2.tsv"
    df = pd.read_csv(data_file, sep="\t")
    df["c5"] = df["c5a"].astype(str).str.strip() + ":" + df["c5b"].astype(str).str.strip()
    grouped = (
        df.groupby("c0", as_index=False)["c5"]
        .apply(lambda s: ",".join(sorted(s)))
        .sort_values("c0")
        .reset_index(drop=True)
    )
    return grouped[["c0", "c5"]]