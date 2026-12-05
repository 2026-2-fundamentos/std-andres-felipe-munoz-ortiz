
import glob
import os
import shutil
import string
import tempfile
import time
from pathlib import Path


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_FOLDER = ACTIVITY_DIR / "data"
SUBMISSION_FOLDER = ACTIVITY_DIR / "submission"


def generate_file_copies(n, input_folder):
    for file in glob.glob(str(DATA_FOLDER / "*")):
        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        for i in range(1, n + 1):
            filename = os.path.basename(file)
            name = os.path.splitext(filename)[0]
            new_filename = f"{name}_{i:05d}.txt"

            with open(input_folder / new_filename, "w", encoding="utf-8") as f:
                f.write(content)


def mapper(sequence):
    pairs_sequence = []

    for _, line in sequence:
        line = line.lower()
        line = line.translate(str.maketrans("", "", string.punctuation))
        line = line.replace("\n", "")
        words = line.split()
        pairs_sequence.extend((word, 1) for word in words)

    return pairs_sequence


def reducer(pairs_sequence):
    result = []

    for key, value in pairs_sequence:
        if result and result[-1][0] == key:
            result[-1] = (key, result[-1][1] + value)
        else:
            result.append((key, value))

    return result


def hadoop(input_folder, output_folder, mapper_fn, reducer_fn):
    sequence = []

    for file in glob.glob(str(input_folder / "*")):
        with open(file, "r", encoding="utf-8") as f:
            for line in f:
                sequence.append((file, line))

    pairs_sequence = mapper_fn(sequence)
    pairs_sequence = sorted(pairs_sequence)
    result = reducer_fn(pairs_sequence)

    os.makedirs(output_folder)

    with open(output_folder / "part-00000", "w", encoding="utf-8") as f:
        for key, value in result:
            f.write(f"{key}\t{value}\n")

    with open(output_folder / "_SUCCESS", "w", encoding="utf-8") as f:
        f.write("")


def copy_hdfs_output_to_submission(output_folder):
    if SUBMISSION_FOLDER.exists():
        shutil.rmtree(SUBMISSION_FOLDER)

    SUBMISSION_FOLDER.mkdir(parents=True)

    for file in output_folder.iterdir():
        shutil.copy2(file, SUBMISSION_FOLDER)


if __name__ == "__main__":
    start_time = time.time()

    with tempfile.TemporaryDirectory(prefix="P101_") as temporary_directory:
        temporary_directory = Path(temporary_directory)
        input_folder = temporary_directory / "input"
        output_folder = temporary_directory / "output"

        input_folder.mkdir()

        generate_file_copies(1000, input_folder)

        hadoop(
            input_folder=input_folder,
            output_folder=output_folder,
            mapper_fn=mapper,
            reducer_fn=reducer,
        )

        copy_hdfs_output_to_submission(output_folder)

    end_time = time.time()
    print(f"Tiempo de ejecución: {end_time - start_time:.2f} segundos")
