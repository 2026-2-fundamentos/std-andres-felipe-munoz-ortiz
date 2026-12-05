import csv
import gzip
from pathlib import Path


def pregunta_08():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    grupos = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            valor = int(fila[1])
            letra = fila[0]

            if valor not in grupos:
                grupos[valor] = set()

            grupos[valor].add(letra)

    return [
        (valor, sorted(letras))
        for valor, letras in sorted(grupos.items())
    ]