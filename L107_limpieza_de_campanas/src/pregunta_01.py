from pathlib import Path
import pandas as pd


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(data_dir.glob("bank-marketing-campaing-*.csv.gz"))
    df = pd.concat(
        [pd.read_csv(f, compression="gzip") for f in files],
        ignore_index=True,
    )

    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # 1. client.csv
    client = pd.DataFrame(
        {
            "client_id": df["client_id"].astype(int),
            "age": df["age"].astype(int),
            "job": (
                df["job"]
                .astype(str)
                .str.strip()
                .str.replace(".", "", regex=False)
                .str.replace("-", "_", regex=False)
            ),
            "marital": df["marital"].astype(str).str.strip(),
            "education": (
                df["education"]
                .astype(str)
                .str.strip()
                .str.replace(".", "_", regex=False)
                .replace({"unknown": pd.NA, "nan": pd.NA})
            ),
            "credit_default": (df["credit_default"].astype(str).str.strip() == "yes").astype(int),
            "mortgage": (df["mortgage"].astype(str).str.strip() == "yes").astype(int),
        }
    )

    # 2. campaign.csv
    month_str = df["month"].astype(str).str.strip().str.lower()
    day_str = df["day"].astype(str).str.strip().str.zfill(2)
    last_contact_date = pd.to_datetime(
        "2022-" + month_str + "-" + day_str,
        format="%Y-%b-%d",
        errors="coerce",
    )
    if last_contact_date.isna().any():
        last_contact_date = last_contact_date.fillna(
            pd.to_datetime(
                "2022-" + month_str + "-" + day_str,
                format="%Y-%B-%d",
                errors="coerce",
            )
        )
    if last_contact_date.isna().any():
        last_contact_date = last_contact_date.fillna(
            pd.to_datetime(
                "2022-" + month_str + "-" + day_str,
                format="%Y-%m-%d",
                errors="coerce",
            )
        )

    campaign = pd.DataFrame(
        {
            "client_id": df["client_id"].astype(int),
            "number_contacts": df["number_contacts"].astype(int),
            "contact_duration": df["contact_duration"].astype(int),
            "previous_campaign_contacts": df["previous_campaign_contacts"].astype(int),
            "previous_outcome": (
                df["previous_outcome"].astype(str).str.strip() == "success"
            ).astype(int),
            "campaign_outcome": (
                df["campaign_outcome"].astype(str).str.strip() == "yes"
            ).astype(int),
            "last_contact_date": last_contact_date.dt.strftime("%Y-%m-%d"),
        }
    )

    # 3. economics.csv
    economics = pd.DataFrame(
        {
            "client_id": df["client_id"].astype(int),
            "cons_price_idx": df["cons_price_idx"].astype(float),
            "euribor_three_months": df["euribor_three_months"].astype(float),
        }
    )

    client.to_csv(submission_dir / "client.csv", index=False)
    campaign.to_csv(submission_dir / "campaign.csv", index=False)
    economics.to_csv(submission_dir / "economics.csv", index=False)

    return client, campaign, economics