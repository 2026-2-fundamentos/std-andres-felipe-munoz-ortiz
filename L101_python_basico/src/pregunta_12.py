import csv
import gzip
from pathlib import Path


def pregunta_12():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    sumas = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            letra = fila[0]
            metricas = fila[4].split(",")

            for metrica in metricas:
                clave, valor = metrica.split(":")
                valor = int(valor)

                sumas[letra] = sumas.get(letra, 0) + valor

    return dict(sorted(sumas.items()))