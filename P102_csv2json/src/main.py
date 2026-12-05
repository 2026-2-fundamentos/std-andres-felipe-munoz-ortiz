
import csv
import json
from pathlib import Path


def main():
    activity_dir = Path(__file__).resolve().parents[1]
    input_file = activity_dir / "data" / "drivers.csv"
    output_dir = activity_dir / "submission"
    output_file = output_dir / "drivers.json"

    output_dir.mkdir(parents=True, exist_ok=True)

    fields = ["driverId", "name", "certified", "wage-plan"]

    with input_file.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        records = [
            {field: row[field] for field in fields}
            for row in reader
        ]

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=4)


if __name__ == "__main__":
    main()
