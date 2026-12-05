import pandas as pd
from pathlib import Path


def pregunta_11():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    resultado = tabla.groupby("c0")["c4"].apply(
        lambda valores: ",".join(sorted(valores))
    )

    return resultado.reset_index()