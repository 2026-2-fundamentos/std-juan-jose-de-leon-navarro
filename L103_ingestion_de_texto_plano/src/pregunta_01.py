from pathlib import Path
import re
import pandas as pd


def pregunta_01():
    data_file = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"
    lines = data_file.read_text(encoding="utf-8").splitlines()

    row_pattern = re.compile(
        r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s+(.*)$"
    )
    rows = []
    current = None

    for line in lines:
        match = row_pattern.match(line)
        if match:
            if current is not None:
                rows.append(current)
            cluster, count, pct, kw_start = match.groups()
            current = {
                "cluster": int(cluster),
                "cantidad_de_palabras_clave": int(count),
                "porcentaje_de_palabras_clave": float(pct.replace(",", ".")),
                "kw_chunks": [kw_start],
            }
        elif current is not None:
            stripped = line.strip()
            if not stripped or set(stripped) <= {"-", "="}:
                if current["kw_chunks"] and not re.match(
                    r"^\s*\d+\s+\d+\s+\d+,\d+\s*%", line
                ):
                    # Ignore separator or blank lines inside/between blocks
                    pass
                continue
            # If the line looks like part of keywords (indented or text continuation)
            if not re.match(r"^\s*(Cluster|Cantidad|Porcentaje|Principales)\b", stripped, re.IGNORECASE):
                current["kw_chunks"].append(stripped)

    if current is not None:
        rows.append(current)

    records = []
    for item in rows:
        raw_kw = " ".join(item["kw_chunks"])
        raw_kw = re.sub(r"\s+", " ", raw_kw).strip().rstrip(".")
        keywords = [
            re.sub(r"\s+", " ", part.strip())
            for part in raw_kw.split(",")
            if part.strip()
        ]
        records.append(
            {
                "cluster": item["cluster"],
                "cantidad_de_palabras_clave": item["cantidad_de_palabras_clave"],
                "porcentaje_de_palabras_clave": item["porcentaje_de_palabras_clave"],
                "principales_palabras_clave": ", ".join(keywords),
            }
        )

    return pd.DataFrame(
        records,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )