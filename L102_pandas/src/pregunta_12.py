import pandas as pd
from pathlib import Path


def pregunta_12():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl2.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    tabla["c5"] = tabla["c5a"].astype(str) + ":" + tabla["c5b"].astype(str)

    resultado = tabla.groupby("c0")["c5"].apply(
        lambda valores: ",".join(sorted(valores))
    )

    return resultado.reset_index()