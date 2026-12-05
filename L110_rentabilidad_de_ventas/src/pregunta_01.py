from pathlib import Path
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base = Path(__file__).resolve().parents[1]
    datos = pd.read_csv(
    base / "data" / "superstore_orders.csv.gz",
    sep=";",
    decimal=","
)

    perdida = datos["Profit"] < 0

    resumen = pd.DataFrame([{
        "lines": len(datos),
        "orders": datos["Order ID"].nunique(),
        "sales": datos["Sales"].sum(),
        "profit": datos["Profit"].sum(),
        "profit_margin": datos["Profit"].sum() / datos["Sales"].sum(),
        "loss_lines": perdida.sum(),
        "loss_line_rate": perdida.mean(),
        "lost_profit": -datos.loc[perdida, "Profit"].sum()
    }])

    condiciones = [
        datos["Discount"] == 0,
        (datos["Discount"] > 0) & (datos["Discount"] <= 0.05),
        (datos["Discount"] > 0.05) & (datos["Discount"] <= 0.10)
    ]

    rangos = ["0%", "1%-5%", "6%-10%"]

    datos["discount_band"] = pd.Categorical(
        pd.Series(
            pd.Categorical(
                pd.Series(pd.NA, index=datos.index),
                categories=rangos + ["más de 10%"]
            )
        ),
        categories=rangos + ["más de 10%"],
        ordered=True
    )

    datos.loc[condiciones[0], "discount_band"] = "0%"
    datos.loc[condiciones[1], "discount_band"] = "1%-5%"
    datos.loc[condiciones[2], "discount_band"] = "6%-10%"
    datos.loc[datos["Discount"] > 0.10, "discount_band"] = "más de 10%"

    descuentos = []

    for rango in rangos + ["más de 10%"]:
        grupo = datos[datos["discount_band"] == rango]
        ventas = grupo["Sales"].sum()
        utilidad = grupo["Profit"].sum()
        perdidas = grupo["Profit"] < 0

        descuentos.append({
            "discount_band": rango,
            "lines": len(grupo),
            "sales": ventas,
            "profit": utilidad,
            "profit_margin": utilidad / ventas,
            "loss_line_rate": perdidas.mean(),
            "lost_profit": -grupo.loc[perdidas, "Profit"].sum()
        })

    discount_summary = pd.DataFrame(descuentos)

    segmentos = datos.groupby(
        ["Customer Segment", "Product Category"]
    ).agg(
        lines=("Profit", "size"),
        sales=("Sales", "sum"),
        profit=("Profit", "sum"),
        lost_profit=("Profit", lambda x: -x[x < 0].sum())
    ).reset_index()

    segmentos = segmentos[segmentos["lines"] >= 100].copy()
    segmentos["profit_margin"] = segmentos["profit"] / segmentos["sales"]

    priority_segments = segmentos.sort_values(
        "lost_profit", ascending=False
    ).head(5)

    priority_segments = priority_segments[
        [
            "Customer Segment",
            "Product Category",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "lost_profit"
        ]
    ].reset_index(drop=True)

    output = base / "submission"
    output.mkdir(parents=True, exist_ok=True)

    resumen.to_csv(output / "profitability_summary.csv", index=False)
    discount_summary.to_csv(output / "discount_summary.csv", index=False)
    priority_segments.to_csv(output / "priority_segments.csv", index=False)

    return resumen, discount_summary, priority_segments