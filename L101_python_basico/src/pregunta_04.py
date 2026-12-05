import csv
import gzip
from pathlib import Path


def pregunta_04():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    cantidades = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            mes = fila[2].split("-")[1]
            cantidades[mes] = cantidades.get(mes, 0) + 1

    return sorted(cantidades.items())
