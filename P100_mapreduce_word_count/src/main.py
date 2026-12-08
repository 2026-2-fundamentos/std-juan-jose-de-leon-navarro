from collections import Counter
from pathlib import Path
import re


def main() -> None:
    activity_dir = Path(__file__).resolve().parent.parent
    input_dir = activity_dir / "temp" / "input"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)

    counts: Counter[str] = Counter()

    if input_dir.exists():
        for file_path in sorted(input_dir.iterdir()):
            if file_path.is_file():
                text = file_path.read_text(encoding="utf-8", errors="ignore")
                # Tokeniza palabras en minúsculas; ajusta el patrón si tu taller pide otro criterio
                words = re.findall(r"[a-zA-Z0-9_]+", text.lower())
                counts.update(words)

    part_file = submission_dir / "part-00000"
    with part_file.open("w", encoding="utf-8", newline="\n") as out:
        for word in sorted(counts):
            out.write(f"{word}\t{counts[word]}\n")

    (submission_dir / "_SUCCESS").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()