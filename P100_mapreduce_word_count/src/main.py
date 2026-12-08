from collections import Counter
from pathlib import Path
import re


def collect_input_files(activity_dir: Path) -> list[Path]:
    candidate_dirs = [
        activity_dir / "temp" / "input",
        activity_dir / "data",
    ]
    for directory in candidate_dirs:
        if directory.is_dir():
            files = sorted(
                path for path in directory.rglob("*") if path.is_file() and path.name != ".gitkeep"
            )
            if files:
                return files
    return []


def main() -> None:
    activity_dir = Path(__file__).resolve().parent.parent
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    counts: Counter[str] = Counter()

    for file_path in collect_input_files(activity_dir):
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        words = re.findall(r"[a-zA-Z0-9_]+", text.lower())
        counts.update(words)

    part_file = submission_dir / "part-00000"
    with part_file.open("w", encoding="utf-8", newline="\n") as out:
        for word in sorted(counts):
            out.write(f"{word}\t{counts[word]}\n")

    (submission_dir / "_SUCCESS").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()