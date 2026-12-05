
import csv
import gzip
from pathlib import Path


def pregunta_03():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    sumas = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            letra = fila[0]
            valor = int(fila[1])

            sumas[letra] = sumas.get(letra, 0) + valor

    return sorted(sumas.items())
