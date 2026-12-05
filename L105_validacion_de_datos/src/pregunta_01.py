from pathlib import Path
import json
import re
import pandas as pd


def main():
    directorio = Path(__file__).resolve().parents[1]
    archivo = directorio / "data" / "ventas.csv.gz"
    salida = directorio / "submission" / "data_quality_report.json"

    df = pd.read_csv(archivo, dtype=str, keep_default_na=False)

    df.columns = [
        columna.replace("\ufeff", "").strip().lower().replace(" ", "_")
        for columna in df.columns
    ]

    columnas_requeridas = [
        "supplier_id",
        "supplier",
        "country",
        "city",
        "purchase_date",
        "amount",
        "discount",
        "weight",
        "units",
        "unit_price",
        "contact_email"
    ]

    columnas_archivo = list(df.columns)

    faltantes = sorted(set(columnas_requeridas) - set(columnas_archivo))
    inesperadas = sorted(set(columnas_archivo) - set(columnas_requeridas))

    faltantes_por_columna = {
        columna: int(
            (df[columna].str.strip().eq("") | df[columna].str.strip().eq("N/A")).sum()
        )
        for columna in columnas_archivo
    }

    duplicados = int(df.duplicated().sum())

    duplicados_proveedor = 0
    if "supplier_id" in df.columns:
        duplicados_proveedor = int(
            df["supplier_id"].duplicated(keep=False).sum()
        )

    correos_invalidos = 0
    if "contact_email" in df.columns:
        patron_email = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        correos_invalidos = int(
            (~df["contact_email"].str.match(patron_email)).sum()
        )

    unidades_invalidas = 0
    if "units" in df.columns:
        unidades = pd.to_numeric(df["units"], errors="coerce")
        presentes = ~(df["units"].str.strip().eq("") | df["units"].str.strip().eq("N/A"))
        unidades_invalidas = int(
            (presentes & (unidades.isna() | (unidades <= 0) | (unidades % 1 != 0))).sum()
        )

    paises = sorted(df["country"].unique().tolist()) if "country" in df.columns else []

    reporte = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "missing_required_columns": faltantes,
        "unexpected_columns": inesperadas,
        "duplicate_row_count": duplicados,
        "duplicate_supplier_id_row_count": duplicados_proveedor,
        "missing_value_count_by_column": faltantes_por_columna,
        "invalid_email_count": correos_invalidos,
        "invalid_unit_count": unidades_invalidas,
        "country_values": paises
    }

    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(
        json.dumps(reporte, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    return reporte