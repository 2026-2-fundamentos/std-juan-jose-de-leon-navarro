from pathlib import Path
import pandas as pd


def pregunta_11():
    data_file = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    df = pd.read_csv(data_file, sep="\t", header=None, compression="gzip")

    totals = {}
    for _, row in df.iterrows():
        val = int(row.iloc[1])
        codes_raw = row.iloc[3]
        if pd.notna(codes_raw) and str(codes_raw).strip():
            for code in str(codes_raw).split(","):
                code = code.strip()
                if code:
                    totals[code] = totals.get(code, 0) + val

    return {code: int(totals[code]) for code in sorted(totals)}
