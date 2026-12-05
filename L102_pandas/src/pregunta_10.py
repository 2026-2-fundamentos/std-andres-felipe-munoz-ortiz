import pandas as pd
from pathlib import Path


def pregunta_10():
    archivo = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"

    tabla = pd.read_csv(archivo, sep="\t")

    resultado = tabla.groupby("c1")["c2"].apply(
        lambda valores: ":".join(map(str, sorted(valores)))
    )

    return resultado.to_frame()