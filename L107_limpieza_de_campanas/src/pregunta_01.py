
from pathlib import Path
import pandas as pd


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    directorio = Path(__file__).resolve().parents[1]
    archivos = sorted((directorio / "data").glob("bank-marketing-campaing-*.csv.gz"))

    df = pd.concat(
        [pd.read_csv(archivo, compression="gzip") for archivo in archivos],
        ignore_index=True
    )

    df = df.drop(columns=["Unnamed: 0"], errors="ignore")

    client = df[
        [
            "client_id",
            "age",
            "job",
            "marital",
            "education",
            "credit_default",
            "mortgage"
        ]
    ].copy()

    client["job"] = (
        client["job"]
        .str.replace(".", "", regex=False)
        .str.replace("-", "_", regex=False)
    )

    client["education"] = (
        client["education"]
        .str.replace(".", "_", regex=False)
        .replace("unknown", pd.NA)
    )

    client["credit_default"] = client["credit_default"].eq("yes").astype(int)
    client["mortgage"] = client["mortgage"].eq("yes").astype(int)

    campaign = df[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "month",
            "day"
        ]
    ].copy()

    campaign["previous_outcome"] = campaign["previous_outcome"].eq("success").astype(int)
    campaign["campaign_outcome"] = campaign["campaign_outcome"].eq("yes").astype(int)

    meses = {
        "jan": "01",
        "feb": "02",
        "mar": "03",
        "apr": "04",
        "may": "05",
        "jun": "06",
        "jul": "07",
        "aug": "08",
        "sep": "09",
        "oct": "10",
        "nov": "11",
        "dec": "12"
    }

    campaign["last_contact_date"] = (
        "2022-"
        + campaign["month"].map(meses)
        + "-"
        + campaign["day"].astype(str).str.zfill(2)
    )

    campaign = campaign[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "last_contact_date"
        ]
    ]

    economics = df[
        [
            "client_id",
            "cons_price_idx",
            "euribor_three_months"
        ]
    ].copy()

    salida = directorio / "submission"
    salida.mkdir(parents=True, exist_ok=True)

    client.to_csv(salida / "client.csv", index=False)
    campaign.to_csv(salida / "campaign.csv", index=False)
    economics.to_csv(salida / "economics.csv", index=False)

    return client, campaign, economics
