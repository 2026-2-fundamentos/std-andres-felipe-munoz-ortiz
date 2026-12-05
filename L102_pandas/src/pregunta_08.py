import pandas as pd
from pathlib import Path


def pregunta_08():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    tabla["suma"] = tabla["c0"] + tabla["c2"]

    return tabla