from pathlib import Path
import pandas as pd


def pregunta_10():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    result = []
    for _, row in df.iterrows():
        letter = str(row.iloc[0])

        codes_raw = row.iloc[3]
        if pd.isna(codes_raw) or str(codes_raw).strip() == "":
            codes_count = 0
        else:
            codes_count = len([x for x in str(codes_raw).split(",") if x.strip()])

        metrics_raw = row.iloc[4]
        if pd.isna(metrics_raw) or str(metrics_raw).strip() == "":
            metrics_count = 0
        else:
            metrics_count = len(
                [x for x in str(metrics_raw).split(":") if ":" in x]
                if False
                else [x for x in str(metrics_raw).split(",") if ":" in x]
            )

        result.append((letter, int(codes_count), int(metrics_count)))

    return result
