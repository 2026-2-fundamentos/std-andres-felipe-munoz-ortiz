import csv
import gzip
from pathlib import Path


def pregunta_05():
    archivo = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    valores = {}

    with gzip.open(archivo, "rt", encoding="utf-8") as datos:
        lector = csv.reader(datos, delimiter="\t")

        for fila in lector:
            letra = fila[0]
            valor = int(fila[1])

            if letra not in valores:
                valores[letra] = [valor, valor]
            else:
                valores[letra][0] = max(valores[letra][0], valor)
                valores[letra][1] = min(valores[letra][1], valor)

    return [
        (letra, valores[letra][0], valores[letra][1])
        for letra in sorted(valores)
    ]
