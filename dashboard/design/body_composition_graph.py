from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime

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
    def __init__(self, user_composition: Sequence[BodyComposition]) -> None:
        self.user_composition = list(user_composition)
        self.weight_measurements = self._build_series(self.user_composition)

    def render(self) -> None:
        if not self.weight_measurements:
            st.info("Sem medições de peso disponíveis para exibir o gráfico.")
            return

        df = self._to_dataframe(self.weight_measurements)
        chart = self._build_chart(df)
        st.altair_chart(chart, height="content", use_container_width=True)

    def _build_series(
        self, compositions: Sequence[BodyComposition]
    ) -> list[WeightMeasurement]:
        daily_real = self._extract_daily_measurements(compositions)
        if not daily_real:
            return []

        ordered_dates = sorted(daily_real.keys())
        if len(ordered_dates) == 1:
            single_day = ordered_dates[0]
            return [daily_real[single_day]]

        return self._interpolate_missing_days(daily_real, ordered_dates)

    @staticmethod
    def _extract_daily_measurements(
        compositions: Sequence[BodyComposition],
    ) -> dict[date, WeightMeasurement]:
        sorted_compositions = sorted(
            compositions, key=lambda item: item.measure_date
        )
        by_day: dict[date, WeightMeasurement] = {}

        for item in sorted_compositions:
            day = item.measure_date.date()
            # Mantém a medição mais recente do dia caso haja mais de uma
            by_day[day] = WeightMeasurement(
                weight=item.weight, datetime=item.measure_date
            )

        return by_day

    @staticmethod
    def _interpolate_missing_days(
        daily_real: dict[date, WeightMeasurement], ordered_dates: list[date]
    ) -> list[WeightMeasurement]:
        series: list[WeightMeasurement] = []

        for idx, start_day in enumerate(ordered_dates[:-1]):
            end_day = ordered_dates[idx + 1]
            start_wm = daily_real[start_day]
            end_wm = daily_real[end_day]

            series.append(start_wm)

            total_days = (end_day - start_day).days
            if total_days <= 1:
                continue

            weight_delta = end_wm.weight - start_wm.weight
            time_delta = end_wm.datetime - start_wm.datetime

            for offset in range(1, total_days):
                ratio = offset / total_days
                interpolated_weight = round(
                    start_wm.weight + weight_delta * ratio, 2
                )
                interpolated_time = start_wm.datetime + time_delta * ratio

                series.append(
                    WeightMeasurement(
                        weight=interpolated_weight,
                        datetime=interpolated_time,
                        estimated=True,
                    )
                )

        series.append(daily_real[ordered_dates[-1]])
        return series

    @staticmethod
    def _to_dataframe(
        measurements: Sequence[WeightMeasurement],
    ) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "Weight": [wm.weight for wm in measurements],
                "Datetime": [wm.datetime for wm in measurements],
                "Estimated": [wm.estimated for wm in measurements],
            }
        )

    @staticmethod
    def _build_chart(df: pd.DataFrame) -> alt.Chart:
        return (
            alt.Chart(df)
            .mark_line(point=alt.OverlayMarkDef(stroke="black", filled=True))
            .encode(
                x=alt.X("Datetime:T", axis=alt.Axis(title="Date")),
                y=alt.Y(
                    "Weight:Q",
                    axis=alt.Axis(title="Weight (kg)"),
                    scale=alt.Scale(
                        domain=(
                            float(df["Weight"].min()),
                            float(df["Weight"].max()),
                        )
                    ),
                ),
                color=alt.condition(
                    alt.datum.Estimated, alt.value("red"), alt.value("blue")
                ),
            )
        )
