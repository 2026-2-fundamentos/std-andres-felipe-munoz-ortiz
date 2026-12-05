import pandas as pd
from pathlib import Path
import re


def pregunta_01():
    archivo = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"

    filas = []

    with open(archivo, encoding="utf-8") as f:
        for linea in f:
            coincidencia = re.match(
                r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s+(.+)$",
                linea
            )

            if coincidencia:
                cluster = int(coincidencia.group(1))
                cantidad = int(coincidencia.group(2))
                porcentaje = float(coincidencia.group(3).replace(",", "."))
                palabras = coincidencia.group(4).strip()

                filas.append({
                    "cluster": cluster,
                    "cantidad_de_palabras_clave": cantidad,
                    "porcentaje_de_palabras_clave": porcentaje,
                    "principales_palabras_clave": palabras
                })

            elif filas and linea.strip():
                filas[-1]["principales_palabras_clave"] += " " + linea.strip()

    for fila in filas:
        palabras = re.sub(r"\s+", " ", fila["principales_palabras_clave"])
        fila["principales_palabras_clave"] = palabras.rstrip(".")

    return pd.DataFrame(filas)
