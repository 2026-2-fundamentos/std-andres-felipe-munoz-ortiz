import csv
import gzip
from pathlib import Path


def pregunta_10():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    resultado = []

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            letra = fila[0]
            cantidad_codes = len(fila[3].split(","))
            cantidad_metrics = len(fila[4].split(","))

            resultado.append((letra, cantidad_codes, cantidad_metrics))

    return resultado