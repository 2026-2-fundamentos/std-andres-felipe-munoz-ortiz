import pandas as pd
from pathlib import Path


def pregunta_03():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    return tabla["c1"].value_counts().sort_index()