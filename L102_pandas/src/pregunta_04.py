import pandas as pd
from pathlib import Path


def pregunta_04():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    return tabla.groupby("c1")["c2"].mean().sort_index()
