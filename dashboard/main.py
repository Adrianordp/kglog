import os

import httpx
import streamlit as st
from dotenv import load_dotenv
from schemas.composition import CompositionRead
from schemas.measurements import MeasurementRead
from schemas.user import UserRead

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
        st.error(
            f"Failed to fetch body measurements for user {user_id}: {response.status_code}"
        )
        return None


def get_body_composition(user_id) -> list[CompositionRead] | None:
    url = f"{API_BASE}/body_composition/user/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return [CompositionRead(**composition) for composition in response.json()]
    else:
        st.error(
            f"Failed to fetch body composition for user {user_id}: {response.status_code}"
        )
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
        measure_date = st.date_input(
            "Measurement date", value=last_measurement.measure_date
        )
        height = st.number_input("Height (cm)", value=last_measurement.height)
        neck = st.number_input("Neck (cm)", value=last_measurement.neck)
        neck_to_shoulder = st.number_input(
            "Neck to shoulder length (cm)", value=last_measurement.neck_to_shoulder
        )
        sleeve = st.number_input("Sleeve length (cm)", value=last_measurement.sleeve)
        bust = st.number_input("Bust (cm)", value=last_measurement.bust)
        left_arm = st.number_input("Left arm (cm)", value=last_measurement.left_arm)
        right_arm = st.number_input("Right arm (cm)", value=last_measurement.right_arm)
        waist = st.number_input("Waist (cm)", value=last_measurement.waist)
        hip = st.number_input("Hip (cm)", value=last_measurement.hip)
        inseam_to_ankle = st.number_input(
            "Inseam to ankle length (cm)", value=last_measurement.inseam_to_ankle
        )
        left_leg = st.number_input("Left leg (cm)", value=last_measurement.left_leg)
        right_leg = st.number_input("Right leg (cm)", value=last_measurement.right_leg)
        left_calf = st.number_input("Left calf (cm)", value=last_measurement.left_calf)
        right_calf = st.number_input(
            "Right calf (cm)", value=last_measurement.right_calf
        )
        shoulders = st.number_input("Shoulders (cm)", value=last_measurement.shoulders)
        trunk = st.number_input("Trunk (cm)", value=last_measurement.trunk)
        pelvis = st.number_input("Pelvis (cm)", value=last_measurement.pelvis)

        submit = st.form_submit_button("Update")

        if submit:
            if height != last_measurement.height:
                st.write(
                    f"Height updated from {last_measurement.height} cm to {height} cm"
                )
            if neck != last_measurement.neck:
                st.write(f"Neck updated from {last_measurement.neck} cm to {neck} cm")
            if neck_to_shoulder != last_measurement.neck_to_shoulder:
                st.write(
                    f"Neck to shoulder length updated from {last_measurement.neck_to_shoulder} cm to {neck_to_shoulder} cm"
                )
            if sleeve != last_measurement.sleeve:
                st.write(
                    f"Sleeve length updated from {last_measurement.sleeve} cm to {sleeve} cm"
                )
            if bust != last_measurement.bust:
                st.write(f"Bust updated from {last_measurement.bust} cm to {bust} cm")
            if left_arm != last_measurement.left_arm:
                st.write(
                    f"Left arm updated from {last_measurement.left_arm} cm to {left_arm} cm"
                )
            if right_arm != last_measurement.right_arm:
                st.write(
                    f"Right arm updated from {last_measurement.right_arm} cm to {right_arm} cm"
                )
            if waist != last_measurement.waist:
                st.write(
                    f"Waist updated from {last_measurement.waist} cm to {waist} cm"
                )
            if hip != last_measurement.hip:
                st.write(f"Hip updated from {last_measurement.hip} cm to {hip} cm")
            if inseam_to_ankle != last_measurement.inseam_to_ankle:
                st.write(
                    f"Inseam to ankle length updated from {last_measurement.inseam_to_ankle} cm to {inseam_to_ankle} cm"
                )
            if left_leg != last_measurement.left_leg:
                st.write(
                    f"Left leg updated from {last_measurement.left_leg} cm to {left_leg} cm"
                )
            if right_leg != last_measurement.right_leg:
                st.write(
                    f"Right leg updated from {last_measurement.right_leg} cm to {right_leg} cm"
                )
            if left_calf != last_measurement.left_calf:
                st.write(
                    f"Left calf updated from {last_measurement.left_calf} cm to {left_calf} cm"
                )
            if right_calf != last_measurement.right_calf:
                st.write(
                    f"Right calf updated from {last_measurement.right_calf} cm to {right_calf} cm"
                )
            if shoulders != last_measurement.shoulders:
                st.write(
                    f"Shoulders updated from {last_measurement.shoulders} cm to {shoulders} cm"
                )
            if trunk != last_measurement.trunk:
                st.write(
                    f"Trunk updated from {last_measurement.trunk} cm to {trunk} cm"
                )
            if pelvis != last_measurement.pelvis:
                st.write(
                    f"Pelvis updated from {last_measurement.pelvis} cm to {pelvis} cm"
                )
else:
    st.write("No body measurements to edit for the first user.")

st.markdown("## Edit Body Composition")
if last_composition:
    with st.form("edit_composition_form"):
        measure_date = st.date_input(
            "Measurement date", value=last_composition.measure_date
        )
        weight = st.number_input("Weight (kg)", value=last_composition.weight)
        fat_percentage = (
            st.number_input(
                "Body fat percentage (%)", value=last_composition.fat_percentage * 100
            )
            / 100
        )
        muscle_percentage = (
            st.number_input(
                "Muscle mass percentage (%)",
                value=last_composition.muscle_percentage * 100,
            )
            / 100
        )
        bone_percentage = (
            st.number_input(
                "Bone mass percentage (%)", value=last_composition.bone_percentage * 100
            )
            / 100
        )
        water_percentage = (
            st.number_input(
                "Water percentage (%)", value=last_composition.water_percentage * 100
            )
            / 100
        )
        visceral_fat = st.number_input(
            "Visceral fat level (cm²)", value=last_composition.visceral_fat
        )

        submit = st.form_submit_button("Update")

        if submit:
            if weight != last_composition.weight:
                st.write(
                    f"Weight updated from {last_composition.weight} kg to {weight} kg"
                )
            if fat_percentage != last_composition.fat_percentage:
                st.write(
                    f"Body fat percentage updated from {last_composition.fat_percentage * 100}% to {fat_percentage * 100}%"
                )
            if muscle_percentage != last_composition.muscle_percentage:
                st.write(
                    f"Muscle mass percentage updated from {last_composition.muscle_percentage * 100}% to {muscle_percentage * 100}%"
                )
            if bone_percentage != last_composition.bone_percentage:
                st.write(
                    f"Bone mass percentage updated from {last_composition.bone_percentage * 100}% to {bone_percentage * 100}%"
                )
            if water_percentage != last_composition.water_percentage:
                st.write(
                    f"Water percentage updated from {last_composition.water_percentage * 100}% to {water_percentage * 100}%"
                )
            if visceral_fat != last_composition.visceral_fat:
                st.write(
                    f"Visceral fat level updated from {last_composition.visceral_fat} cm² to {visceral_fat} cm²"
                )
else:
    st.write("No body composition data to edit for the first user.")
