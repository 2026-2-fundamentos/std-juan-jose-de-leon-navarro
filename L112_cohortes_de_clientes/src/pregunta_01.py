from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    base_dir = Path(__file__).resolve().parents[1]
    data_file = base_dir / "data" / "sales.csv.gz"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_file, compression="gzip", dtype={"CustomerID": str})
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df["order_period"] = df["OrderDate"].dt.to_period("M")

    first_purchase = (
        df.groupby("CustomerID", as_index=False)["order_period"]
        .min()
        .rename(columns={"order_period": "cohort_period"})
    )

    df = df.merge(first_purchase, on="CustomerID", how="inner")
    df["period_index"] = (
        df["order_period"].dt.year - df["cohort_period"].dt.year
    ) * 12 + (df["order_period"].dt.month - df["cohort_period"].dt.month)
    df["cohort_month"] = df["cohort_period"].dt.strftime("%Y-%m")

    retention = (
        df.groupby(["cohort_month", "period_index"], as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "active_customers"})
        .sort_values(["cohort_month", "period_index"])
        .reset_index(drop=True)
    )

    cohort_sizes = (
        retention[retention["period_index"] == 0][
            ["cohort_month", "active_customers"]
        ]
        .rename(columns={"active_customers": "cohort_size"})
    )

    retention = retention.merge(cohort_sizes, on="cohort_month", how="left")
    retention["active_customers"] = retention["active_customers"].astype(int)
    retention["cohort_size"] = retention["cohort_size"].astype(int)
    retention["period_index"] = retention["period_index"].astype(int)
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )

    retention = retention[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ]

    csv_path = submission_dir / "cohort_retention.csv"
    retention.to_csv(csv_path, index=False)

    pivot = retention.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    ).sort_index()
    pivot = pivot.reindex(columns=sorted(pivot.columns))

    matrix = pivot.to_numpy(dtype=float) * 100.0
    masked_matrix = np.ma.masked_invalid(matrix)

    cmap = plt.cm.YlGnBu.copy()
    cmap.set_bad(color="#f4f5f7")

    fig, ax = plt.subplots(figsize=(10, 6))
    im = ax.imshow(masked_matrix, cmap=cmap, aspect="auto", vmin=0, vmax=100)

    ax.set_xticks(np.arange(len(pivot.columns)))
    ax.set_xticklabels([str(col) for col in pivot.columns])
    ax.set_yticks(np.arange(len(pivot.index)))
    ax.set_yticklabels(pivot.index.tolist())

    ax.set_xlabel("Período (meses desde la primera compra)")
    ax.set_ylabel("Cohorte (mes de primera compra)")
    ax.set_title("Retención de clientes por cohorte (%)")

    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            if not np.isnan(val):
                text_color = "white" if val >= 55 else "#111827"
                ax.text(
                    j,
                    i,
                    f"{val:.1f}%",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=8.5,
                )

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Tasa de retención (%)")

    plt.tight_layout()
    png_path = submission_dir / "cohort_retention_heatmap.png"
    plt.savefig(png_path, dpi=200)
    plt.close(fig)

    return retention