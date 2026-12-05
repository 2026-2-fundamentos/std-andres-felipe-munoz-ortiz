
from pathlib import Path
import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base = Path(__file__).resolve().parents[1]

    web = pd.read_csv(base / "data" / "historical_requests_web.csv.gz")
    carta = pd.read_csv(base / "data" / "historical_requests_letter.csv.gz")

    web = web.drop_duplicates().copy()
    carta = carta.drop_duplicates().copy()

    web["channel"] = "web"
    carta["channel"] = "letter"

    datos = pd.concat([carta, web], ignore_index=True)

    datos["in_date"] = pd.to_datetime(datos["in_date"])
    datos["out_date"] = pd.to_datetime(datos["out_date"])

    datos["year"] = datos["in_date"].dt.year

    respondidas = datos["out_date"].notna()

    datos["business_days"] = np.nan
    datos["calendar_days"] = np.nan

    datos.loc[respondidas, "calendar_days"] = (
        datos.loc[respondidas, "out_date"] -
        datos.loc[respondidas, "in_date"]
    ).dt.days

    datos.loc[respondidas, "business_days"] = np.busday_count(
        (datos.loc[respondidas, "in_date"] + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
        (datos.loc[respondidas, "out_date"] + pd.Timedelta(days=1)).values.astype("datetime64[D]")
    )

    datos["on_time"] = (
        respondidas & (datos["business_days"] <= 15)
    )

    channels = []

    for channel, grupo in datos.groupby("channel"):
        channels.append({
            "channel": channel,
            "requests": len(grupo),
            "answered": int(grupo["out_date"].notna().sum()),
            "pending": int(grupo["out_date"].isna().sum()),
            "median_business_days": grupo["business_days"].median(),
            "on_time_rate": grupo["on_time"].sum() / len(grupo)
        })

    channel_summary = pd.DataFrame(channels).sort_values(
        "channel"
    ).reset_index(drop=True)

    yearly_summary = datos.groupby(
        ["year", "channel"], as_index=False
    ).agg(
        requests=("channel", "size"),
        pending=("out_date", lambda x: x.isna().sum()),
        on_time=("on_time", "sum")
    )

    yearly_summary["on_time_rate"] = (
        yearly_summary["on_time"] / yearly_summary["requests"]
    )

    yearly_summary = yearly_summary[
        ["year", "channel", "requests", "pending", "on_time_rate"]
    ].sort_values(
        ["year", "channel"]
    ).reset_index(drop=True)

    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    entry_day_summary = datos.groupby(
        "day_name", as_index=False
    ).agg(
        requests=("day_name", "size"),
        median_calendar_days=("calendar_days", "median"),
        median_business_days=("business_days", "median")
    )

    entry_day_summary["day_name"] = pd.Categorical(
        entry_day_summary["day_name"],
        categories=day_order,
        ordered=True
    )

    entry_day_summary = entry_day_summary.sort_values(
        "day_name"
    ).reset_index(drop=True)

    entry_day_summary["day_name"] = entry_day_summary["day_name"].astype(str)

    output = base / "submission"
    output.mkdir(parents=True, exist_ok=True)

    channel_summary.to_csv(
        output / "channel_summary.csv",
        index=False
    )

    yearly_summary.to_csv(
        output / "yearly_summary.csv",
        index=False
    )

    entry_day_summary.to_csv(
        output / "entry_day_summary.csv",
        index=False
    )

    return channel_summary, yearly_summary, entry_day_summary
