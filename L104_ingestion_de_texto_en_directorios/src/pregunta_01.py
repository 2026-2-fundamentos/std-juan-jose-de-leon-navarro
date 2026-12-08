from pathlib import Path
import pandas as pd


def pregunta_01():
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    submission_dir = base_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    splits = ["train", "test"]
    targets = ["negative", "neutral", "positive"]

    for split in splits:
        rows = []
        for target in sorted(targets):
            target_dir = data_dir / split / target
            for txt_file in sorted(target_dir.glob("*.txt")):
                phrase = txt_file.read_text(encoding="utf-8").strip()
                rows.append({"phrase": phrase, "target": target})

        df = pd.DataFrame(rows, columns=["phrase", "target"])
        df.to_csv(submission_dir / f"{split}_dataset.csv", index=False)