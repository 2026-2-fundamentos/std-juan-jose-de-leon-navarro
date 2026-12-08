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
    )

    summary_path = submission_dir / "summary.csv"
    summary.to_csv(summary_path, index=False)

    top10 = summary.sort_values("miles-logged", ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top10["name"][::-1], top10["miles-logged"][::-1])
    ax.set_title("Top 10 Drivers by Miles Logged")
    ax.set_xlabel("Miles Logged")
    ax.set_ylabel("Driver")
    fig.tight_layout()

    chart_path = submission_dir / "top10_drivers.png"
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()