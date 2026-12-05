import csv
import gzip
from pathlib import Path


def pregunta_09():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    cantidades = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            metricas = fila[4].split(",")

            for metrica in metricas:
                clave, valor = metrica.split(":")
                cantidades[clave] = cantidades.get(clave, 0) + 1

    return dict(sorted(cantidades.items()))