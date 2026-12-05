
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def build_cohort_analysis() -> pd.DataFrame:
    base = Path(__file__).resolve().parents[1]
    datos = pd.read_csv(base / "data" / "sales.csv.gz")

    datos["OrderDate"] = pd.to_datetime(datos["OrderDate"])
    datos = datos.dropna(subset=["CustomerID", "OrderDate"]).copy()

    datos["CustomerID"] = datos["CustomerID"].astype(str)

    primera_compra = datos.groupby("CustomerID")["OrderDate"].min()

    datos["cohort_month"] = datos["CustomerID"].map(
        primera_compra.dt.to_period("M").astype(str)
    )

    datos["order_month"] = datos["OrderDate"].dt.to_period("M")

    datos["cohort_period"] = pd.PeriodIndex(
        datos["cohort_month"], freq="M"
    )

    datos["period_index"] = (
        (datos["order_month"].dt.year - datos["cohort_period"].dt.year) * 12
        + datos["order_month"].dt.month
        - datos["cohort_period"].dt.month
    )

    retencion = datos.groupby(
        ["cohort_month", "period_index"]
    ).agg(
        active_customers=("CustomerID", "nunique")
    ).reset_index()

    tamanos = retencion[retencion["period_index"] == 0][
        ["cohort_month", "active_customers"]
    ].rename(columns={"active_customers": "cohort_size"})

    retencion = retencion.merge(tamanos, on="cohort_month", how="left")

    retencion["retention_rate"] = (
        retencion["active_customers"] / retencion["cohort_size"]
    )

    retencion = retencion[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate"
        ]
    ].sort_values(
        ["cohort_month", "period_index"]
    ).reset_index(drop=True)

    output = base / "submission"
    output.mkdir(parents=True, exist_ok=True)

    retencion.to_csv(output / "cohort_retention.csv", index=False)

    matriz = retencion.pivot(
        index="cohort_month",
        columns="period_index",
        values="retention_rate"
    )

    valores = np.ma.masked_invalid(matriz.to_numpy())

    figura, eje = plt.subplots(figsize=(12, 7))
    mapa = plt.cm.Blues.copy()
    mapa.set_bad("white")

    imagen = eje.imshow(
        valores,
        aspect="auto",
        cmap=mapa,
        vmin=0,
        vmax=1
    )

    eje.set_xticks(range(len(matriz.columns)))
    eje.set_xticklabels(matriz.columns)
    eje.set_yticks(range(len(matriz.index)))
    eje.set_yticklabels(matriz.index)

    eje.set_xlabel("Meses desde la primera compra")
    eje.set_ylabel("Cohorte")
    eje.set_title("Retención de clientes por cohorte")

    for fila in range(matriz.shape[0]):
        for columna in range(matriz.shape[1]):
            valor = matriz.iloc[fila, columna]
            if pd.notna(valor):
                eje.text(
                    columna,
                    fila,
                    f"{valor:.0%}",
                    ha="center",
                    va="center"
                )

    figura.colorbar(imagen, ax=eje, label="Retención")
    figura.tight_layout()
    figura.savefig(
        output / "cohort_retention_heatmap.png",
        dpi=150
    )
    plt.close(figura)

    return retencion
