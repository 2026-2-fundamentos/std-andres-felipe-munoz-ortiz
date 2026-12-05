import csv
import gzip
from pathlib import Path


def pregunta_06():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    valores = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            metricas = fila[4].split(",")

            for metrica in metricas:
                clave, valor = metrica.split(":")
                valor = int(valor)

                if clave not in valores:
                    valores[clave] = [valor, valor]
                else:
                    valores[clave][0] = min(valores[clave][0], valor)
                    valores[clave][1] = max(valores[clave][1], valor)

    return [
        (clave, valores[clave][0], valores[clave][1])
        for clave in sorted(valores)
    ]
