from pathlib import Path
import pandas as pd


def pregunta_10():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(data_file, sep="\t")
    grouped = (
        df.sort_values(["c1", "c2"])
        .groupby("c1")["c2"]
        .apply(lambda s: ":".join(str(x) for x in s))
        .to_frame(name="c2")
    )
    return grouped
