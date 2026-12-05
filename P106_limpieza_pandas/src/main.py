
from pathlib import Path
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv"


def clean_columns(df):
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )
    return df


def clean_text(df):
    df["supplier"] = (
        df["supplier"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    df["country"] = (
        df["country"]
        .astype("string")
        .str.strip()
        .str.upper()
        .replace({"COLOMBIA": "COL", "CO": "COL"})
    )

    df["city"] = (
        df["city"]
        .astype("string")
        .str.strip()
        .str.lower()
        .replace({
            "medellin": "Medellín",
            "medellín": "Medellín",
            "bogotá": "Bogotá",
            "bogota": "Bogotá",
            "sopó": "Sopó",
            "sopo": "Sopó",
            "tenjo": "Tenjo"
        })
    )

    df["contact_email"] = (
        df["contact_email"]
        .astype("string")
        .str.strip()
        .str.lower()
        .replace({"sin correo": pd.NA, "": pd.NA})
    )

    return df


def clean_dates(df):
    dates = df["purchase_date"].astype("string").str.strip()
    parsed = pd.to_datetime(
        dates,
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )
    df["purchase_date"] = parsed.dt.strftime("%Y-%m-%d")
    return df


def clean_discount(df):
    values = df["discount"].astype("string").str.strip()
    values = values.replace(["", "N/A", "nan"], pd.NA)

    percentages = values.str.endswith("%", na=False)
    numbers = pd.to_numeric(
        values.str.replace("%", "", regex=False),
        errors="coerce"
    )

    numbers.loc[percentages] = numbers.loc[percentages] / 100
    numbers.loc[numbers > 1] = numbers.loc[numbers > 1] / 100

    df["discount"] = numbers
    return df


def clean_weight(df):
    values = df["weight"].astype("string").str.strip().str.lower()
    values = values.replace(["", "n/a", "nan"], pd.NA)

    numbers = pd.to_numeric(
        values.str.extract(r"([-+]?\d+(?:[.,]\d+)?)", expand=False)
        .str.replace(",", ".", regex=False),
        errors="coerce"
    )

    grams = values.str.contains("g", na=False) & ~values.str.contains("kg", na=False)
    tons = values.str.contains("ton", na=False)

    numbers.loc[grams] = numbers.loc[grams] / 1000
    numbers.loc[tons] = numbers.loc[tons] * 1000

    df["weight"] = numbers
    return df


def parse_money(value):
    if pd.isna(value):
        return pd.NA

    value = str(value).strip().upper()

    if value in {"", "N/A", "NAN"}:
        return pd.NA

    value = value.replace("COP", "").replace("$", "").replace(" ", "")

    multiplier = 1000 if value.endswith("K") else 1
    value = value.removesuffix("K")

    if "," in value and "." in value:
        if value.rfind(",") > value.rfind("."):
            value = value.replace(".", "").replace(",", ".")
        else:
            value = value.replace(",", "")
    elif "," in value:
        value = value.replace(",", "")
    elif "." in value:
        parts = value.split(".")

        if len(parts[-1]) == 2:
            value = "".join(parts[:-1]) + "." + parts[-1]
        elif all(len(part) == 3 for part in parts[1:]):
            value = "".join(parts)
        else:
            value = "".join(parts)

    try:
        return float(value) * multiplier
    except ValueError:
        return pd.NA


def clean_money(df):
    for column in ["amount", "unit_price"]:
        df[column] = df[column].apply(parse_money).astype("Float64")

    return df


def clean_other_columns(df):
    df["supplier_id"] = (
        df["supplier_id"]
        .astype("string")
        .str.strip()
        .str.replace(r"\.0$", "", regex=True)
        .str.zfill(4)
    )

    df["units"] = pd.to_numeric(df["units"], errors="coerce")

    return df


def main():
    sales = pd.read_csv(INPUT_FILE)

    sales = clean_columns(sales)
    sales = clean_text(sales)
    sales = clean_dates(sales)
    sales = clean_discount(sales)
    sales = clean_weight(sales)
    sales = clean_money(sales)
    sales = clean_other_columns(sales)

    sales = sales[
        [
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
    ]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    sales.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("Archivo limpio guardado en:")
    print(OUTPUT_FILE)

    print("\nDimensiones finales:")
    print(sales.shape)

    print("\nPrimeros registros:")
    print(sales.head())

    print("\nValores vacíos:")
    print(sales.isna().sum())


if __name__ == "__main__":
    main()
