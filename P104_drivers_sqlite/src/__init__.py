from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def main() -> None:
    activity_dir = Path(__file__).resolve().parent.parent
    data_dir = activity_dir / "data"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    drivers = pd.read_csv(data_dir / "drivers.csv")
    timesheet = pd.read_csv(data_dir / "timesheet.csv")

    summary = (
        timesheet.groupby("driverId", as_index=False)[["hours-logged", "miles-logged"]]
        .sum()
        .merge(drivers[["driverId", "name"]], on="driverId")
        .rename(
            columns={
                "driverId": "driver_id",
                "hours-logged": "hours_logged",
                "miles-logged": "miles_logged",
            }
        )
        .sort_values("driver_id")
        .reset_index(drop=True)
    )

    summary.to_csv(submission_dir / "summary.csv", index=False)

    top10 = summary.sort_values("miles_logged", ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top10["name"].astype(str)[::-1], top10["miles_logged"][::-1])
    ax.set_title("Top 10 Drivers by Miles Logged")
    ax.set_xlabel("Miles Logged")
    ax.set_ylabel("Driver")
    fig.tight_layout()

    fig.savefig(submission_dir / "top10_drivers.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()