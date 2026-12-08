from pathlib import Path
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    base_dir = Path(__file__).resolve().parents[1]
    data_file = base_dir / "data" / "flights_by_carrier_day_hour.csv.gz"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_file, compression="gzip")
    df["scheduled_departure_hour"] = pd.to_numeric(
        df["scheduled_departure_hour"], errors="coerce"
    ).astype(int)
    df["operated_flights"] = pd.to_numeric(
        df["operated_flights"], errors="coerce"
    )
    df["delayed_departure_15_flights"] = pd.to_numeric(
        df["delayed_departure_15_flights"], errors="coerce"
    )

    # 1. Tasa nacional de demora por hora programada de salida (0 a 23)
    hourly = (
        df.groupby("scheduled_departure_hour", as_index=False)[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .sort_values("scheduled_departure_hour")
        .reset_index(drop=True)
    )
    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"] / hourly["operated_flights"]
    )

    all_hours = pd.DataFrame({"scheduled_departure_hour": range(24)})
    hourly = (
        all_hours.merge(hourly, on="scheduled_departure_hour", how="left")
        .fillna(
            {
                "operated_flights": 0,
                "delayed_departure_15_flights": 0,
                "delay_rate": 0.0,
            }
        )
    )
    hourly["scheduled_departure_hour"] = hourly["scheduled_departure_hour"].astype(int)
    hourly["operated_flights"] = hourly["operated_flights"].astype(int)
    hourly["delayed_departure_15_flights"] = hourly[
        "delayed_departure_15_flights"
    ].astype(int)
    hourly = hourly[
        [
            "scheduled_departure_hour",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
        ]
    ]

    # 2. Demoras esperadas por aerolínea según su mezcla horaria
    carrier_hour = df.groupby(
        ["reporting_airline", "scheduled_departure_hour"], as_index=False
    )["operated_flights"].sum()
    carrier_hour = carrier_hour.merge(
        hourly[["scheduled_departure_hour", "delay_rate"]],
        on="scheduled_departure_hour",
        how="left",
    )
    carrier_hour["expected_hour_delays"] = (
        carrier_hour["operated_flights"] * carrier_hour["delay_rate"]
    )
    expected_by_carrier = carrier_hour.groupby(
        "reporting_airline", as_index=False
    )["expected_hour_delays"].sum().rename(
        columns={"expected_hour_delays": "expected_delayed_flights"}
    )

    # Totales observados por aerolínea y filtro >= 100,000 vuelos operados
    carriers = df.groupby("reporting_airline", as_index=False)[
        ["operated_flights", "delayed_departure_15_flights"]
    ].sum()
    carriers = carriers[carriers["operated_flights"] >= 100_000].copy()
    carriers = carriers.merge(expected_by_carrier, on="reporting_airline", how="left")

    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )
    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"]
        / carriers["expected_delayed_flights"]
    )
    carriers["crude_rank"] = (
        carriers["delay_rate"].rank(ascending=False, method="min").astype(int)
    )
    carriers["adjusted_rank"] = (
        carriers["observed_to_expected_ratio"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    carriers = carriers.sort_values(
        by=["adjusted_rank", "reporting_airline"], ascending=[True, True]
    ).reset_index(drop=True)
    carriers["operated_flights"] = carriers["operated_flights"].astype(int)
    carriers["delayed_departure_15_flights"] = carriers[
        "delayed_departure_15_flights"
    ].astype(int)

    carriers = carriers[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank",
        ]
    ]

    hourly.to_csv(submission_dir / "hourly_delay_rates.csv", index=False)
    carriers.to_csv(submission_dir / "carrier_adjusted_delays.csv", index=False)

    return hourly, carriers