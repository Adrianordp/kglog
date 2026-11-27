from dataclasses import dataclass
from datetime import datetime, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from entities.body_composition import BodyComposition


@dataclass
class WeightMeasurement:
    weight: float
    datetime: datetime
    estimated: bool = False


class BodyCompositionGraph:
    def __init__(self, first_user_composition: list[BodyComposition]):
        self.first_user_composition = first_user_composition

        self.weight_measurements: list[WeightMeasurement] = []

        for composition in first_user_composition:
            self.weight_measurements.append(
                WeightMeasurement(
                    weight=composition.weight, datetime=composition.measure_date
                )
            )

        first_day = first_user_composition[0].measure_date.date()
        last_day = first_user_composition[-1].measure_date.date()
        self.days_range = [
            first_day + timedelta(days=i)
            for i in range((last_day - first_day).days + 1)
        ]

        previous_measurement = None
        wm_generator = (wm for wm in self.weight_measurements)
        for current_day in self.days_range:
            if current_day in [
                wm.datetime.date() for wm in self.weight_measurements
            ]:
                previous_measurement = next(
                    (
                        wm
                        for wm in wm_generator
                        if wm.datetime.date() == current_day
                    ),
                    None,
                )
                continue
            next_measurement = None
            for wm in self.weight_measurements:
                if wm.datetime.date() > current_day:
                    next_measurement = wm
                    break

            if previous_measurement and next_measurement:
                interpolated_weight = previous_measurement.weight + (
                    next_measurement.weight - previous_measurement.weight
                ) * (
                    (current_day - previous_measurement.datetime.date()).days
                ) / (
                    (
                        next_measurement.datetime.date()
                        - previous_measurement.datetime.date()
                    ).days
                )
                self.weight_measurements.append(
                    WeightMeasurement(
                        weight=round(interpolated_weight, 2),
                        datetime=datetime.combine(
                            current_day, datetime.min.time()
                        ),
                        estimated=True,
                    )
                )
                self.weight_measurements.sort(key=lambda wm: wm.datetime)

        df = pd.DataFrame(
            {
                "Weight": [wm.weight for wm in self.weight_measurements],
                "Datetime": [wm.datetime for wm in self.weight_measurements],
                "Estimated": [wm.estimated for wm in self.weight_measurements],
            }
        )
        chart = (
            alt.Chart(df)
            .mark_line(point=alt.OverlayMarkDef(stroke="black", filled=True))
            .encode(
                x=alt.X("Datetime", axis=alt.Axis(title="Date")),
                y=alt.Y(
                    "Weight",
                    axis=alt.Axis(title="Weight (kg)"),
                    scale=alt.Scale(
                        domain=(df["Weight"].min(), df["Weight"].max())
                    ),
                ),
                color=alt.condition(
                    alt.datum.Estimated, alt.value("red"), alt.value("blue")
                ),
            )
        )
        st.altair_chart(
            chart,
            height="content",
            use_container_width=True,
        )
