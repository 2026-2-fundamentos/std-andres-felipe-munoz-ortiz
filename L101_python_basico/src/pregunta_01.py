import csv
import gzip
from pathlib import Path


def pregunta_01():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")
        resultado = sum(int(fila[1]) for fila in lector)

    return resultado
