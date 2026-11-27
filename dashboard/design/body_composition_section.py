import os
from datetime import datetime

import httpx
import streamlit as st
from dotenv import load_dotenv

from entities.body_composition import BodyComposition

load_dotenv()

API_HOST = os.getenv("API_HOST", "api")
API_PORT = os.getenv("API_PORT", "8001")
API_BASE = f"http://{API_HOST}:{API_PORT}"


class BodyCompositionSection:
    def __init__(self, user_id):
        self.user_id = user_id
        self.first_user_compositions = self.get_body_compositions(user_id)

    def get_body_compositions(self, user_id) -> list[BodyComposition] | None:
        url = f"{API_BASE}/body_composition/user/{user_id}"
        response = httpx.get(url)

        if response.status_code == 200:
            bc = []
            for composition in response.json():
                measurement_date = composition.get("measure_date")
                if measurement_date:
                    composition["measure_date"] = datetime.fromisoformat(
                        measurement_date
                    )
                bc.append(BodyComposition(**composition))
            return bc
        else:
            st.error(
                f"Failed to fetch body composition for user {user_id}: "
                f"{response.status_code}"
            )
            return None

    def add_body_composition(
        self, measure_date: datetime, weight: float, user_id: int
    ):
        st.markdown("## Add New Body Composition")
        with st.form("add_body_composition_form"):
            measure_date = st.datetime_input("Measurement date")
            weight = st.number_input("Weight (kg)")
            submit_button = st.form_submit_button("Add Body Composition")
            if submit_button:
                new_composition = {
                    "id_user": user_id,
                    "measure_date": measure_date.isoformat(),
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
                        f"Failed to add body composition: {response.status_code}"
                    )

    def edit_last_body_composition(
        self, last_compositions: list[BodyComposition]
    ):
        st.markdown("## Edit Body Composition")
        last_composition = last_compositions[-1] if last_compositions else None
        if last_composition:
            with st.form("edit_composition_form"):
                measure_date = st.datetime_input(
                    "Measurement datetime",
                    value=last_composition.measure_date.replace(tzinfo=None),
                )
                weight = st.number_input(
                    "Weight (kg)", value=last_composition.weight
                )
                submit = st.form_submit_button("Update")

                if submit:
                    update_data = {
                        "weight": weight,
                        "measure_date": measure_date.isoformat(),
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
