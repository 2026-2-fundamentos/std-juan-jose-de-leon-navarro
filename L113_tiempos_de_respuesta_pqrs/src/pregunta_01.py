from pathlib import Path
import numpy as np
import pandas as pd


def _compute_business_days(in_dates: pd.Series, out_dates: pd.Series) -> pd.Series:
    mask = in_dates.notna() & out_dates.notna()
    result = pd.Series(np.nan, index=in_dates.index, dtype="float64")
    if not mask.any():
        return result

    start = (in_dates.loc[mask] + pd.Timedelta(days=1)).to_numpy(dtype="datetime64[D]")
    end = (out_dates.loc[mask] + pd.Timedelta(days=1)).to_numpy(dtype="datetime64[D]")
    counts = np.busday_count(start, end, weekmask="1111100").astype("float64")
    result.loc[mask] = counts
    return result


def _load_channel(path: Path, channel_name: str) -> pd.DataFrame:
    df = pd.read_csv(path, compression="gzip").drop_duplicates().copy()
    df["channel"] = channel_name
    df["in_date"] = pd.to_datetime(df["in_date"], errors="coerce").dt.normalize()
    df["out_date"] = pd.to_datetime(df["out_date"], errors="coerce").dt.normalize()
    df["year"] = df["in_date"].dt.year.astype("Int64")

    answered_mask = df["out_date"].notna()
    df["is_answered"] = answered_mask
    df["is_pending"] = ~answered_mask

    df["calendar_days"] = np.where(
        answered_mask,
        (df["out_date"] - df["in_date"]).dt.days.astype("float64"),
        np.nan,
    )
    df["business_days"] = _compute_business_days(df["in_date"], df["out_date"])
    df["on_time"] = answered_mask & (df["business_days"] <= 15.0)
    return df


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    letter_df = _load_channel(data_dir / "historical_requests_letter.csv.gz", "letter")
    web_df = _load_channel(data_dir / "historical_requests_web.csv.gz", "web")
    df = pd.concat([letter_df, web_df], ignore_index=True)

    # 1. Resumen por canal (orden alfabético: letter, web)
    channel_rows = []
    for ch in ["letter", "web"]:
        sub = df[df["channel"] == ch]
        answered_sub = sub[sub["is_answered"]]
        channel_rows.append(
            {
                "channel": ch,
                "requests": int(len(sub)),
                "answered": int(sub["is_answered"].sum()),
                "pending": int(sub["is_pending"].sum()),
                "median_business_days": float(answered_sub["business_days"].median()),
                "on_time_rate": float(sub["on_time"].mean()),
            }
        )
    channels = pd.DataFrame(channel_rows)[
        [
            "channel",
            "requests",
            "answered",
            "pending",
            "median_business_days",
            "on_time_rate",
        ]
    ]

    # 2. Resumen anual por año de entrada y canal
    yearly_rows = []
    for (yr, ch), sub in df.groupby(["year", "channel"], dropna=True):
        yearly_rows.append(
            {
                "year": int(yr),
                "channel": ch,
                "requests": int(len(sub)),
                "pending": int(sub["is_pending"].sum()),
                "on_time_rate": float(sub["on_time"].mean()),
            }
        )
    yearly = pd.DataFrame(yearly_rows).sort_values(["year", "channel"]).reset_index(drop=True)[
        ["year", "channel", "requests", "pending", "on_time_rate"]
    ]

    # 3. Resumen por día de entrada (lunes a domingo, ambos canales)
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    day_rows = []
    for day in day_order:
        sub = df[df["day_name"] == day]
        answered_sub = sub[sub["is_answered"]]
        day_rows.append(
            {
                "day_name": day,
                "requests": int(len(sub)),
                "median_calendar_days": float(answered_sub["calendar_days"].median()),
                "median_business_days": float(answered_sub["business_days"].median()),
            }
        )
    days = pd.DataFrame(day_rows)[
        [
            "day_name",
            "requests",
            "median_calendar_days",
            "median_business_days",
        ]
    ]

    channels.to_csv(submission_dir / "channel_summary.csv", index=False)
    yearly.to_csv(submission_dir / "yearly_summary.csv", index=False)
    days.to_csv(submission_dir / "entry_day_summary.csv", index=False)

    return channels, yearly, days