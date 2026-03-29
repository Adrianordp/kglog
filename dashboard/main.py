import os

import streamlit as st
import httpx


from dotenv import load_dotenv

from schemas.user import UserRead
from schemas.measurements import MeasurementRead
from schemas.composition import CompositionRead


load_dotenv()

API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = os.getenv("API_PORT", "8000")
API_BASE = f"http://{API_HOST}:{API_PORT}"

def get_users() -> list[UserRead]:
    url = f"{API_BASE}/users/"
    response = httpx.get(url)

    if response.status_code == 200:
        return [UserRead(**user) for user in response.json()]
    else:
        st.error(f"Failed to fetch users: {response.status_code}")
        return []
    
def get_user(user_id) -> UserRead | None:
    url = f"{API_BASE}/users/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return UserRead(**response.json())
    else:
        st.error(f"Failed to fetch user {user_id}: {response.status_code}")
        return None
    
def get_body_measurements(user_id) -> list[MeasurementRead] | None:
    url = f"{API_BASE}/body_measurements/user/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return [MeasurementRead(**measurement) for measurement in response.json()]
    else:
        st.error(f"Failed to fetch body measurements for user {user_id}: {response.status_code}")
        return None
    
def get_body_composition(user_id) -> list[CompositionRead] | None:
    url = f"{API_BASE}/body_composition/user/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return [CompositionRead(**composition) for composition in response.json()]
    else:
        st.error(f"Failed to fetch body composition for user {user_id}: {response.status_code}")
        return None
    
st.title("KGLOG dashboard")

users = get_users()
first_user = get_user(users[0].id) if users else None
first_user_measurements = get_body_measurements(users[0].id) if users else None
first_user_composition = get_body_composition(users[0].id) if users else None

st.markdown("## First user")
st.json(first_user.model_dump_json())

st.markdown("## Body Measurements")
last_measurement = first_user_measurements[-1] if first_user_measurements else None

if last_measurement:
    st.json(last_measurement.model_dump_json())
else:
    st.write("No body measurements found for the first user.")

st.markdown("## Body Composition")
last_composition = first_user_composition[-1] if first_user_composition else None

if last_composition:
    st.json(last_composition.model_dump_json())
else:
    st.write("No body composition data found for the first user.")

st.markdown("## Edit Body Measurements")
if last_measurement:
    with st.form("edit_measurement_form"):
        bust = st.number_input("Bust (cm)", value=last_measurement.bust)
        height = st.number_input("Height (cm)", value=last_measurement.height)
        submit = st.form_submit_button("Update")

        if submit:
            st.write(f"Updated bust: {bust} cm, height: {height} cm")
else:
    st.write("No body measurements to edit for the first user.")

