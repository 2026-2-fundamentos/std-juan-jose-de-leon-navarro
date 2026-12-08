import json
from pathlib import Path
import pandas as pd


def _assign_age_group(age: pd.Series) -> pd.Series:
    a = pd.to_numeric(age, errors="coerce")
    return pd.cut(
        a,
        bins=[17.5, 29.5, 39.5, 49.5, 64.5],
        labels=["18-29", "30-39", "40-49", "50-64"],
    ).astype(object)


def _assign_bmi_group(bmi: pd.Series) -> pd.Series:
    b = pd.to_numeric(bmi, errors="coerce")
    return pd.cut(
        b,
        bins=[-float("inf"), 18.5, 25.0, 30.0, float("inf")],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False,
    ).astype(object)


def _assign_children_group(children: pd.Series) -> pd.Series:
    c = pd.to_numeric(children, errors="coerce")
    return pd.cut(
        c,
        bins=[-float("inf"), 0.5, 2.5, float("inf")],
        labels=["0", "1-2", "3+"],
    ).astype(object)


def pregunta_01():
    base_dir = Path(__file__).resolve().parents[1]
    data_file = base_dir / "data" / "insurance.csv.gz"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_file, compression="gzip")

    orig_qis = ["age", "sex", "bmi", "children", "region"]
    orig_sizes = df.groupby(orig_qis, dropna=False).size()
    original_k = int(orig_sizes.min()) if len(orig_sizes) > 0 else 0
    original_unique_records = int(orig_sizes[orig_sizes == 1].sum())

    work = df.copy()
    work["age_group"] = _assign_age_group(work["age"])
    work["bmi_group"] = _assign_bmi_group(work["bmi"])
    work["children_group"] = _assign_children_group(work["children"])

    schemes_def = {
        "with_children": [
            "age_group",
            "sex",
            "bmi_group",
            "children_group",
            "region",
        ],
        "without_children": [
            "age_group",
            "sex",
            "bmi_group",
            "region",
        ],
    }

    k_threshold = 5
    schemes_report = {}
    published_frames = {}

    for scheme_name, qis in schemes_def.items():
        class_counts = (
            work.groupby(qis, dropna=False, observed=False)
            .size()
            .reset_index(name="class_size")
        )
        equivalence_classes = int(len(class_counts))
        k_before_suppression = (
            int(class_counts["class_size"].min()) if equivalence_classes > 0 else 0
        )

        merged = work.merge(class_counts, on=qis, how="left")
        published_mask = merged["class_size"] >= k_threshold
        suppressed_records = int((~published_mask).sum())
        published_df = merged.loc[published_mask].copy()
        published_records = int(len(published_df))

        pub_class_stats = (
            published_df.groupby(qis, dropna=False, observed=False)["smoker"]
            .agg(
                class_size="size",
                distinct_smokers=lambda s: s.nunique(dropna=False),
            )
        )
        pub_class_stats = pub_class_stats[pub_class_stats["class_size"] > 0]
        published_classes = int(len(pub_class_stats))

        no_div_classes = pub_class_stats[pub_class_stats["distinct_smokers"] <= 1]
        classes_without_smoker_diversity = int(len(no_div_classes))
        records_without_smoker_diversity = int(no_div_classes["class_size"].sum())

        schemes_report[scheme_name] = {
            "quasi_identifiers": qis,
            "equivalence_classes": equivalence_classes,
            "k_before_suppression": k_before_suppression,
            "suppressed_records": suppressed_records,
            "published_records": published_records,
            "published_classes": published_classes,
            "classes_without_smoker_diversity": classes_without_smoker_diversity,
            "records_without_smoker_diversity": records_without_smoker_diversity,
        }

        out_cols = qis + ["smoker", "charges"]
        published_frames[scheme_name] = published_df[out_cols].reset_index(drop=True)

    selected_scheme = min(
        schemes_def.keys(),
        key=lambda s: schemes_report[s]["suppressed_records"],
    )
    selected_df = published_frames[selected_scheme]

    smoker_orig_num = df["smoker"].map({"yes": 1, "no": 0, True: 1, False: 0})
    smoker_pub_num = selected_df["smoker"].map({"yes": 1, "no": 0, True: 1, False: 0})

    report = {
        "original_k": original_k,
        "original_unique_records": original_unique_records,
        "schemes": schemes_report,
        "selected_scheme": selected_scheme,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(selected_df["charges"].mean()),
        "smoker_rate_original": float(smoker_orig_num.mean()),
        "smoker_rate_published": float(smoker_pub_num.mean()),
    }

    with (submission_dir / "privacy_report.json").open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    selected_df.to_csv(submission_dir / "insurance_published.csv", index=False)

    return report