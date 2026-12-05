
from pathlib import Path
import json
import pandas as pd


def pregunta_01():
    directorio = Path(__file__).resolve().parents[1]
    archivo = directorio / "data" / "insurance.csv.gz"
    salida = directorio / "submission"
    salida.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(archivo, compression="gzip")

    columnas_originales = ["age", "sex", "bmi", "children", "region"]
    grupos_originales = df.groupby(columnas_originales, dropna=False).size()

    original_k = int(grupos_originales.min())
    original_unique_records = int((grupos_originales == 1).sum())

    df["age_group"] = pd.cut(
        df["age"],
        bins=[18, 30, 40, 50, 65],
        labels=["18-29", "30-39", "40-49", "50-64"],
        right=False
    )

    df["bmi_group"] = pd.cut(
        df["bmi"],
        bins=[float("-inf"), 18.5, 25, 30, float("inf")],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False
    )

    df["children_group"] = pd.cut(
        df["children"],
        bins=[-1, 0, 2, float("inf")],
        labels=["0", "1-2", "3+"]
    )

    esquemas = {
        "with_children": [
            "age_group",
            "sex",
            "bmi_group",
            "children_group",
            "region"
        ],
        "without_children": [
            "age_group",
            "sex",
            "bmi_group",
            "region"
        ]
    }

    resultados = {}
    publicados = {}

    for nombre, columnas in esquemas.items():
        grupos = df.groupby(columnas, observed=True, dropna=False)

        tamanos = grupos.size()
        clases_publicadas = tamanos[tamanos >= 5]
        clases_sin_diversidad = grupos["smoker"].nunique()
        clases_sin_diversidad = clases_sin_diversidad[
            (clases_sin_diversidad == 1)
            & clases_sin_diversidad.index.isin(clases_publicadas.index)
        ]

        mascara = df.groupby(
            columnas,
            observed=True,
            dropna=False
        )[columnas[0]].transform("size") >= 5

        datos_publicados = df.loc[mascara].copy()
        publicados[nombre] = datos_publicados

        resultados[nombre] = {
            "quasi_identifiers": columnas,
            "equivalence_classes": int(len(tamanos)),
            "k_before_suppression": int(tamanos.min()),
            "suppressed_records": int((tamanos[tamanos < 5]).sum()),
            "published_records": int(len(datos_publicados)),
            "published_classes": int(len(clases_publicadas)),
            "classes_without_smoker_diversity": int(len(clases_sin_diversidad)),
            "records_without_smoker_diversity": int(
                tamanos.loc[clases_sin_diversidad.index].sum()
            )
        }

    selected_scheme = min(
        resultados,
        key=lambda nombre: resultados[nombre]["suppressed_records"]
    )

    df_publicado = publicados[selected_scheme]
    columnas_publicacion = esquemas[selected_scheme] + ["smoker", "charges"]

    df_publicado[columnas_publicacion].to_csv(
        salida / "insurance_published.csv",
        index=False
    )

    reporte = {
        "original_k": original_k,
        "original_unique_records": original_unique_records,
        "schemes": resultados,
        "selected_scheme": selected_scheme,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(df_publicado["charges"].mean()),
        "smoker_rate_original": float(df["smoker"].eq("yes").mean()),
        "smoker_rate_published": float(
            df_publicado["smoker"].eq("yes").mean()
        )
    }

    with open(salida / "privacy_report.json", "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False)

    return reporte
