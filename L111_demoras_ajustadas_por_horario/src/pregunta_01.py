
from pathlib import Path
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    base = Path(__file__).resolve().parents[1]
    datos = pd.read_csv(base / "data" / "flights_by_carrier_day_hour.csv.gz")

    hourly = datos.groupby("scheduled_departure_hour", as_index=False).agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum")
    )

    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"] / hourly["operated_flights"]
    )

    hourly = hourly[
        [
            "scheduled_departure_hour",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate"
        ]
    ].sort_values("scheduled_departure_hour").reset_index(drop=True)

    por_hora = datos.groupby(
        ["reporting_airline", "scheduled_departure_hour"],
        as_index=False
    ).agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum")
    )

    por_hora = por_hora.merge(
        hourly[["scheduled_departure_hour", "delay_rate"]],
        on="scheduled_departure_hour",
        how="left"
    )

    por_hora["expected_delayed_flights"] = (
        por_hora["operated_flights"] * por_hora["delay_rate"]
    )

    carriers = por_hora.groupby("reporting_airline", as_index=False).agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum"),
        expected_delayed_flights=("expected_delayed_flights", "sum")
    )

    carriers = carriers[carriers["operated_flights"] >= 100000].copy()

    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )

    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"] /
        carriers["expected_delayed_flights"]
    )

    carriers["crude_rank"] = carriers["delay_rate"].rank(
        ascending=False, method="min"
    ).astype(int)

    carriers["adjusted_rank"] = carriers[
        "observed_to_expected_ratio"
    ].rank(
        ascending=False, method="min"
    ).astype(int)

    carriers = carriers.sort_values("adjusted_rank").reset_index(drop=True)

    carriers = carriers[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank"
        ]
    ]

    output = base / "submission"
    output.mkdir(parents=True, exist_ok=True)

    hourly.to_csv(output / "hourly_delay_rates.csv", index=False)
    carriers.to_csv(output / "carrier_adjusted_delays.csv", index=False)

    return hourly, carriers
