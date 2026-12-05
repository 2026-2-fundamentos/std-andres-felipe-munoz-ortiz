
from pathlib import Path
import pandas as pd
import unicodedata
import re


def normalizar_texto(valor):
    if pd.isna(valor):
        return valor

    valor = str(valor).strip().lower()
    valor = unicodedata.normalize("NFKD", valor)
    valor = valor.encode("ascii", "ignore").decode("ascii")
    valor = re.sub(r"[-_]+", " ", valor)
    valor = " ".join(valor.split())

    return valor


def pregunta_01():
    directorio = Path(__file__).resolve().parents[1]
    archivo = directorio / "data" / "solicitudes_de_credito.csv.gz"
    salida = directorio / "submission" / "solicitudes_de_credito.csv"

    columnas = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito"
    ]

    df = pd.read_csv(archivo, sep=";")
    df = df.iloc[:, 1:]
    df = df[columnas]

    columnas_texto = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito"
    ]

    for columna in columnas_texto:
        df[columna] = df[columna].apply(normalizar_texto)

    df["estrato"] = pd.to_numeric(
        df["estrato"].astype("string").str.replace(
            r"[^\d-]", "", regex=True
        ),
        errors="coerce"
    )

    montos = (
        df["monto_del_credito"]
        .astype("string")
        .str.strip()
        .str.replace(",", "", regex=False)
        .str.replace(r"\.0+$", "", regex=True)
        .str.replace(r"[^\d-]", "", regex=True)
    )

    df["monto_del_credito"] = pd.to_numeric(
        montos,
        errors="coerce"
    )

    fechas_originales = df["fecha_de_beneficio"].astype("string").str.strip()
    fechas = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")

    for formato in ["%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d"]:
        fechas_parseadas = pd.to_datetime(
            fechas_originales,
            format=formato,
            errors="coerce"
        )
        fechas = fechas.fillna(fechas_parseadas)

    df["fecha_de_beneficio"] = fechas.dt.strftime("%Y-%m-%d")

    columnas_obligatorias = [
        columna for columna in columnas
        if columna != "comuna_ciudadano"
    ]

    df = df.dropna(subset=columnas_obligatorias)
    df = df.drop_duplicates()

    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)

    salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(salida, sep=";", index=False)
