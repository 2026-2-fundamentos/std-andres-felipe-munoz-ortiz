import pandas as pd
from pathlib import Path


def pregunta_09():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    tabla["year"] = tabla["c3"].str[:4]

    return tabla