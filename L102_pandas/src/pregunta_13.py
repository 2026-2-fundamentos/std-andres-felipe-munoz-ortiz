import pandas as pd
from pathlib import Path


def pregunta_13():
    carpeta = Path(__file__).resolve().parents[1] / "data"

    tabla0 = pd.read_csv(carpeta / "tbl0.tsv", sep="\t")
    tabla2 = pd.read_csv(carpeta / "tbl2.tsv", sep="\t")

    combinada = pd.merge(tabla0, tabla2, on="c0")

    resultado = combinada.groupby("c1")["c5b"].sum().sort_index()

    return resultado