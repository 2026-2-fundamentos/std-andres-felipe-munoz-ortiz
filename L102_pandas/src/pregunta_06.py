import pandas as pd
from pathlib import Path


def pregunta_06():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    return sorted(tabla["c4"].str.upper().unique())