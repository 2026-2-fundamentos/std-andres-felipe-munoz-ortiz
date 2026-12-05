import csv
import gzip
from pathlib import Path


def pregunta_11():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    sumas = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            valor = int(fila[1])
            codigos = fila[3].split(",")

            for codigo in codigos:
                sumas[codigo] = sumas.get(codigo, 0) + valor

    return dict(sorted(sumas.items()))