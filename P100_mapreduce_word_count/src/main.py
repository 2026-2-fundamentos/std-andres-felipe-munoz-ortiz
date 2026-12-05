import shutil
import string
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
INPUT_DIR = ACTIVITY_DIR / "temp" / "input"
OUTPUT_DIR = ACTIVITY_DIR / "temp" / "output"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def main():
    for directory in [INPUT_DIR, OUTPUT_DIR, SUBMISSION_DIR]:
        if directory.exists():
            shutil.rmtree(directory)
        directory.mkdir(parents=True)

    for file in DATA_DIR.glob("*.txt"):
        shutil.copy(file, INPUT_DIR / file.name)

    counts = {}

    for file in INPUT_DIR.glob("*.txt"):
        content = file.read_text(encoding="utf-8").lower()
        content = content.translate(str.maketrans("", "", string.punctuation))

        for word in content.split():
            counts[word] = counts.get(word, 0) + 1000

    output_file = OUTPUT_DIR / "part-00000"

    with output_file.open("w", encoding="utf-8") as file:
        for word, count in sorted(counts.items()):
            file.write(f"{word}\t{count}\n")

    shutil.copy(output_file, SUBMISSION_DIR / "part-00000")
    (SUBMISSION_DIR / "_SUCCESS").touch()


if __name__ == "__main__":
    main()