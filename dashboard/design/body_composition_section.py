import os
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import httpx
import streamlit as st
from dotenv import load_dotenv

from design.log import LOG
from entities.body_composition import BodyComposition

load_dotenv()

API_HOST = os.getenv("API_HOST", "api")
API_PORT = os.getenv("API_PORT", "8001")
API_BASE = f"http://{API_HOST}:{API_PORT}"


class BodyCompositionSection:
    def __init__(self, user_id):
        self.user_id = user_id
        user_tz_name = st.context.timezone
        self.user_tz = ZoneInfo(user_tz_name)
        self.body_compositions = self.get_body_compositions(user_id)

    def get_body_compositions(self, user_id) -> list[BodyComposition] | None:
        LOG.info("get_body_compositions")
        LOG.debug("user_id: %s", user_id)

        url = f"{API_BASE}/body_composition/user/{user_id}"
        response = httpx.get(url)

        if response.status_code == 200:
            bc = []
            for composition in response.json():
                measurement_date = composition.get("measure_date")
                dt = (
                    datetime.fromisoformat(measurement_date)
                    .replace(tzinfo=UTC)
                    .astimezone(self.user_tz)
                )
                composition["measure_date"] = dt
                bc.append(BodyComposition(**composition))
            return bc
        else:
            st.error(
                f"Failed to fetch body composition for user {user_id}: "
                f"{response.status_code}"
            )
            return None

    def add_body_composition(self, user_id: int):
        LOG.info("add_body_composition")
        LOG.debug("user_id: %s", user_id)

        st.markdown("## Add New Body Composition")
        with st.form("add_body_composition_form"):
            measure_date_input = st.datetime_input(
                "Measurement date", value=datetime.now(self.user_tz)
            ).replace(tzinfo=self.user_tz)
            weight = st.number_input("Weight (kg)")
            submit_button = st.form_submit_button("Add Body Composition")
            if submit_button:
                measure_date_submit = measure_date_input.astimezone(
                    UTC
                ).replace(tzinfo=None)
                new_composition = {
                    "id_user": user_id,
                    "measure_date": measure_date_submit.isoformat(),
                    "weight": weight,
                }
                response = httpx.post(
                    f"{API_BASE}/body_composition",
                    json=new_composition,
                    follow_redirects=True,
                )
                if response.status_code == 201:
                    st.success("Body composition added successfully.")
                else:
                    st.error(
                        "Failed to add body composition: "
                        f"{response.status_code}"
                    )

    def edit_last_body_composition(
        self, last_compositions: list[BodyComposition]
    ):
        LOG.info("edit_last_body_composition")
        LOG.debug("last_compositions: %s", last_compositions)

        st.markdown("## Edit Body Composition")
        last_composition = last_compositions[-1] if last_compositions else None
        if last_composition:
            with st.form("edit_composition_form"):
                measure_date_input = st.datetime_input(
                    "Measure datetime",
                    value=last_composition.measure_date.astimezone(
                        self.user_tz
                    ),
                ).replace(tzinfo=self.user_tz)
                weight = st.number_input(
                    "Weight (kg)", value=last_composition.weight
                )
                submit = st.form_submit_button("Update")

                if submit:
                    measure_date_submit = measure_date_input.astimezone(
                        UTC
                    ).replace(tzinfo=None)
                    update_data = {
                        "weight": weight,
                        "measure_date": measure_date_submit.isoformat(),
                    }
                    response = httpx.put(
                        f"{API_BASE}/body_composition/{last_composition.id}",
                        json=update_data,
                    )
                    if response.status_code == 200:
                        st.write("Body composition updated successfully.")
                    else:
                        st.write("Failed to update body composition.")
        else:
            st.write("No body composition data to edit for the selected user.")
