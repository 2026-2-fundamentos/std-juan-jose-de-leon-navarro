from pathlib import Path
import numpy as np
import pandas as pd


def _read_superstore_csv(data_file: Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(data_file, compression="gzip")
        if {"Order ID", "Sales", "Profit", "Discount"}.issubset(df.columns):
            return df
    except pd.errors.ParserError:
        pass

    for sep in [";", "\t", "|"]:
        try:
            df = pd.read_csv(data_file, compression="gzip", sep=sep)
            if {"Order ID", "Sales", "Profit", "Discount"}.issubset(df.columns):
                return df
        except pd.errors.ParserError:
            continue

    return pd.read_csv(data_file, compression="gzip", sep=None, engine="python")


def _parse_decimal(series: pd.Series) -> pd.Series:
    if series.dtype == object or pd.api.types.is_string_dtype(series):
        cleaned = (
            series.astype(str)
            .str.strip()
            .str.replace(" ", "", regex=False)
            .str.replace(",", ".", regex=False)
        )
        return pd.to_numeric(cleaned, errors="coerce")
    return pd.to_numeric(series, errors="coerce")


def _assign_discount_band(discount: pd.Series) -> pd.Series:
    d = _parse_decimal(discount)
    conditions = [
        d == 0,
        (d > 0) & (d <= 0.05),
        (d > 0.05) & (d <= 0.10),
        d > 0.10,
    ]
    choices = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    return pd.Series(
        np.select(conditions, choices, default="más de 10%"),
        index=discount.index,
    )


def _compute_metrics(df: pd.DataFrame) -> dict:
    lines = int(len(df))
    sales = float(df["Sales"].sum()) if lines > 0 else 0.0
    profit = float(df["Profit"].sum()) if lines > 0 else 0.0
    profit_margin = float(profit / sales) if sales != 0 else 0.0

    is_loss = df["Profit"] < 0
    loss_lines = int(is_loss.sum()) if lines > 0 else 0
    loss_line_rate = float(loss_lines / lines) if lines > 0 else 0.0
    lost_profit = float(-df.loc[is_loss, "Profit"].sum()) if lines > 0 else 0.0

    return {
        "lines": lines,
        "sales": sales,
        "profit": profit,
        "profit_margin": profit_margin,
        "loss_lines": loss_lines,
        "loss_line_rate": loss_line_rate,
        "lost_profit": lost_profit,
    }


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base_dir = Path(__file__).resolve().parents[1]
    data_file = base_dir / "data" / "superstore_orders.csv.gz"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = _read_superstore_csv(data_file)
    df["Sales"] = _parse_decimal(df["Sales"])
    df["Profit"] = _parse_decimal(df["Profit"])
    df["discount_band"] = _assign_discount_band(df["Discount"])

    # 1. Resumen general
    overall = _compute_metrics(df)
    orders = int(df["Order ID"].nunique()) if len(df) > 0 else 0
    summary = pd.DataFrame(
        [
            {
                "lines": overall["lines"],
                "orders": orders,
                "sales": overall["sales"],
                "profit": overall["profit"],
                "profit_margin": overall["profit_margin"],
                "loss_lines": overall["loss_lines"],
                "loss_line_rate": overall["loss_line_rate"],
                "lost_profit": overall["lost_profit"],
            }
        ]
    )[
        [
            "lines",
            "orders",
            "sales",
            "profit",
            "profit_margin",
            "loss_lines",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    # 2. Resumen por rango de descuento
    band_order = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    discount_rows = []
    for band in band_order:
        sub = df[df["discount_band"] == band]
        m = _compute_metrics(sub)
        discount_rows.append(
            {
                "discount_band": band,
                "lines": m["lines"],
                "sales": m["sales"],
                "profit": m["profit"],
                "profit_margin": m["profit_margin"],
                "loss_line_rate": m["loss_line_rate"],
                "lost_profit": m["lost_profit"],
            }
        )
    discounts = pd.DataFrame(discount_rows)[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]

    # 3. Top 5 segmentos cliente-categoría con >= 100 líneas por mayor lost_profit
    segment_rows = []
    for (seg, cat), grp in df.groupby(["Customer Segment", "Product Category"], dropna=False):
        m = _compute_metrics(grp)
        if m["lines"] >= 100:
            segment_rows.append(
                {
                    "Customer Segment": seg,
                    "Product Category": cat,
                    "lines": m["lines"],
                    "sales": m["sales"],
                    "profit": m["profit"],
                    "profit_margin": m["profit_margin"],
                    "lost_profit": m["lost_profit"],
                }
            )

    segments = pd.DataFrame(segment_rows)
    if not segments.empty:
        segments = (
            segments.sort_values(by="lost_profit", ascending=False)
            .head(5)
            .reset_index(drop=True)
        )
        segments = segments[
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]

    summary.to_csv(submission_dir / "profitability_summary.csv", index=False)
    discounts.to_csv(submission_dir / "discount_summary.csv", index=False)
    segments.to_csv(submission_dir / "priority_segments.csv", index=False)

    return summary, discounts, segments