import os
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta

import altair as alt
import httpx
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from entities.body_composition import BodyComposition
from entities.body_measurements import BodyMeasurements
from entities.user import User

load_dotenv()

API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = os.getenv("API_PORT", "8001")
API_BASE = f"http://{API_HOST}:{API_PORT}"


def get_users() -> list[User]:
    url = f"{API_BASE}/users/"
    response = httpx.get(url)

    if response.status_code == 200:
        return [User(**user) for user in response.json()]
    else:
        st.error(f"Failed to fetch users: {response.status_code}")
        return []


def get_user(user_id) -> User | None:
    url = f"{API_BASE}/users/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return User(**response.json())
    else:
        st.error(f"Failed to fetch user {user_id}: {response.status_code}")
        return None


def get_body_measurements(user_id) -> list[BodyMeasurements] | None:
    url = f"{API_BASE}/body_measurements/user/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return [
            BodyMeasurements(**measurement) for measurement in response.json()
        ]
    else:
        st.error(
            f"Failed to fetch body measurements for user {user_id}: "
            f"{response.status_code}"
        )
        return None


def get_body_composition(user_id) -> list[BodyComposition] | None:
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


st.title("KGLOG dashboard")

users = get_users()

st.markdown("## Select user")
selected_user_id = st.selectbox(
    "Select a user",
    options=[user.id for user in users],
    format_func=lambda user_id: next(
        (user.username for user in users if user.id == user_id), str(user_id)
    ),
)
selected_user = get_user(selected_user_id) if selected_user_id else None
st.json(selected_user.__dict__)


first_user_measurements = get_body_measurements(selected_user_id)
first_user_composition = get_body_composition(selected_user_id)

st.markdown("## Last Body Measurements")
last_measurement = (
    first_user_measurements[-1] if first_user_measurements else None
)

if last_measurement:
    st.json(last_measurement.__dict__)
else:
    st.write("No body measurements found for the selected user.")

st.markdown("## Add New Body Composition")
with st.form("add_body_composition_form"):
    measure_date = st.datetime_input("Measurement date")
    weight = st.number_input("Weight (kg)")
    submit_button = st.form_submit_button("Add Body Composition")
    if submit_button:
        new_composition = {
            "id_user": selected_user_id,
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
            st.error(f"Failed to add body composition: {response.status_code}")

st.markdown("## Last Body Composition")
last_composition = (
    first_user_composition[-1] if first_user_composition else None
)

if last_composition:
    st.json(last_composition.__dict__)
else:
    st.write("No body composition data found for the selected user.")

st.markdown("## Edit Body Measurements")
if last_measurement:
    with st.form("edit_measurement_form"):
        measure_date = st.datetime_input(
            "Measurement datetime",
            value=last_measurement.measure_date.replace(tzinfo=None),
        )
        height = st.number_input("Height (cm)", value=last_measurement.height)
        neck = st.number_input("Neck (cm)", value=last_measurement.neck)
        neck_to_shoulder = st.number_input(
            "Neck to shoulder length (cm)",
            value=last_measurement.neck_to_shoulder,
        )
        sleeve = st.number_input(
            "Sleeve length (cm)", value=last_measurement.sleeve
        )
        bust = st.number_input("Bust (cm)", value=last_measurement.bust)
        left_arm = st.number_input(
            "Left arm (cm)", value=last_measurement.left_arm
        )
        right_arm = st.number_input(
            "Right arm (cm)", value=last_measurement.right_arm
        )
        waist = st.number_input("Waist (cm)", value=last_measurement.waist)
        hip = st.number_input("Hip (cm)", value=last_measurement.hip)
        inseam_to_ankle = st.number_input(
            "Inseam to ankle length (cm)",
            value=last_measurement.inseam_to_ankle,
        )
        left_leg = st.number_input(
            "Left leg (cm)", value=last_measurement.left_leg
        )
        right_leg = st.number_input(
            "Right leg (cm)", value=last_measurement.right_leg
        )
        left_calf = st.number_input(
            "Left calf (cm)", value=last_measurement.left_calf
        )
        right_calf = st.number_input(
            "Right calf (cm)", value=last_measurement.right_calf
        )
        shoulders = st.number_input(
            "Shoulders (cm)", value=last_measurement.shoulders
        )
        trunk = st.number_input("Trunk (cm)", value=last_measurement.trunk)
        pelvis = st.number_input("Pelvis (cm)", value=last_measurement.pelvis)

        submit = st.form_submit_button("Update")

        if submit:
            if height != last_measurement.height:
                st.write(
                    f"Height updated from {last_measurement.height} cm to "
                    f"{height} cm"
                )
            if neck != last_measurement.neck:
                st.write(
                    f"Neck updated from {last_measurement.neck} cm to {neck} cm"
                )
            if neck_to_shoulder != last_measurement.neck_to_shoulder:
                st.write(
                    "Neck to shoulder length updated from "
                    f"{last_measurement.neck_to_shoulder} cm to "
                    f"{neck_to_shoulder} cm"
                )
            if sleeve != last_measurement.sleeve:
                st.write(
                    f"Sleeve length updated from {last_measurement.sleeve} cm "
                    f"to {sleeve} cm"
                )
            if bust != last_measurement.bust:
                st.write(
                    f"Bust updated from {last_measurement.bust} cm to {bust} cm"
                )
            if left_arm != last_measurement.left_arm:
                st.write(
                    f"Left arm updated from {last_measurement.left_arm} cm to "
                    f"{left_arm} cm"
                )
            if right_arm != last_measurement.right_arm:
                st.write(
                    f"Right arm updated from {last_measurement.right_arm} cm "
                    f"to {right_arm} cm"
                )
            if waist != last_measurement.waist:
                st.write(
                    f"Waist updated from {last_measurement.waist} cm to "
                    f"{waist} cm"
                )
            if hip != last_measurement.hip:
                st.write(
                    f"Hip updated from {last_measurement.hip} cm to {hip} cm"
                )
            if inseam_to_ankle != last_measurement.inseam_to_ankle:
                st.write(
                    "Inseam to ankle length updated from "
                    f"{last_measurement.inseam_to_ankle} cm to "
                    f"{inseam_to_ankle} cm"
                )
            if left_leg != last_measurement.left_leg:
                st.write(
                    f"Left leg updated from {last_measurement.left_leg} cm to "
                    f"{left_leg} cm"
                )
            if right_leg != last_measurement.right_leg:
                st.write(
                    f"Right leg updated from {last_measurement.right_leg} cm "
                    f"to {right_leg} cm"
                )
            if left_calf != last_measurement.left_calf:
                st.write(
                    f"Left calf updated from {last_measurement.left_calf} cm "
                    f"to {left_calf} cm"
                )
            if right_calf != last_measurement.right_calf:
                st.write(
                    f"Right calf updated from {last_measurement.right_calf} cm "
                    f"to {right_calf} cm"
                )
            if shoulders != last_measurement.shoulders:
                st.write(
                    f"Shoulders updated from {last_measurement.shoulders} cm "
                    f"to {shoulders} cm"
                )
            if trunk != last_measurement.trunk:
                st.write(
                    f"Trunk updated from {last_measurement.trunk} cm to "
                    f"{trunk} cm"
                )
            if pelvis != last_measurement.pelvis:
                st.write(
                    f"Pelvis updated from {last_measurement.pelvis} cm to "
                    f"{pelvis} cm"
                )
else:
    st.write("No body measurements to edit for the selected user.")

st.markdown("## Edit Body Composition")
if last_composition:
    with st.form("edit_composition_form"):
        measure_date = st.datetime_input(
            "Measurement datetime",
            value=last_composition.measure_date.replace(tzinfo=None),
        )
        weight = st.number_input("Weight (kg)", value=last_composition.weight)

        # value = None
        # if last_composition.fat_percentage is not None:
        #     value = last_composition.fat_percentage * 100
        # fat_percentage = st.number_input("Body fat percentage (%)", value=value)
        # if fat_percentage is not None:
        #     fat_percentage /= 100

        # value = None
        # if last_composition.muscle_percentage is not None:
        #     value = last_composition.muscle_percentage * 100
        # muscle_percentage = st.number_input(
        #     "Muscle mass percentage (%)", value=value
        # )
        # if muscle_percentage is not None:
        #     muscle_percentage /= 100

        # value = None
        # if last_composition.bone_percentage is not None:
        #     value = last_composition.bone_percentage * 100
        # bone_percentage = st.number_input(
        #     "Bone mass percentage (%)", value=value
        # )
        # if bone_percentage is not None:
        #     bone_percentage /= 100

        # value = None
        # if last_composition.water_percentage is not None:
        #     value = last_composition.water_percentage * 100
        # water_percentage = st.number_input("Water percentage (%)", value=value)
        # if water_percentage is not None:
        #     water_percentage /= 100

        # value = None
        # if last_composition.visceral_fat is not None:
        #     value = last_composition.visceral_fat
        # visceral_fat = st.number_input("Visceral fat level (cm²)", value=value)

        submit = st.form_submit_button("Update")

        if submit:
            update_data = {
                "weight": weight,
                "measure_date": measure_date.isoformat(),
            }
            # if fat_percentage != last_composition.fat_percentage:
            #     last_fat_float_or_none = None
            #     if last_composition.fat_percentage is not None:
            #         last_fat_float_or_none = (
            #             last_composition.fat_percentage * 100
            #         )
            #     fat_float_or_none = None
            #     if fat_percentage is not None:
            #         fat_float_or_none = fat_percentage * 100

            #     st.write(
            #         "Body fat percentage updated from "
            #         f"{last_fat_float_or_none}% to {fat_float_or_none}%"
            #     )
            # if muscle_percentage != last_composition.muscle_percentage:
            #     last_muscle_float_or_none = None
            #     if last_composition.muscle_percentage is not None:
            #         last_muscle_float_or_none = (
            #             last_composition.muscle_percentage * 100
            #         )
            #     muscle_float_or_none = None
            #     if muscle_percentage is not None:
            #         muscle_float_or_none = muscle_percentage * 100

            #     st.write(
            #         "Muscle mass percentage updated from "
            #         f"{last_muscle_float_or_none}% to {muscle_float_or_none}%"
            #     )
            # if bone_percentage != last_composition.bone_percentage:
            #     last_bone_float_or_none = None
            #     if last_composition.bone_percentage is not None:
            #         last_bone_float_or_none = (
            #             last_composition.bone_percentage * 100
            #         )
            #     bone_float_or_none = None
            #     if bone_percentage is not None:
            #         bone_float_or_none = bone_percentage * 100

            #     st.write(
            #         "Bone mass percentage updated from "
            #         f"{last_bone_float_or_none}% to {bone_float_or_none}%"
            #     )
            # if water_percentage != last_composition.water_percentage:
            #     last_water_float_or_none = None
            #     if last_composition.water_percentage is not None:
            #         last_water_float_or_none = (
            #             last_composition.water_percentage * 100
            #         )
            #     water_float_or_none = None
            #     if water_percentage is not None:
            #         water_float_or_none = water_percentage * 100

            #     st.write(
            #         "Water percentage updated from "
            #         f"{last_water_float_or_none}% to {water_float_or_none}%"
            #     )
            # if visceral_fat != last_composition.visceral_fat:
            #     st.write(
            #         "Visceral fat level updated from "
            #         f"{last_composition.visceral_fat} cm² to {visceral_fat} cm²"
            #     )
            print("Updating body composition with data:", update_data)
            response = httpx.put(
                f"{API_BASE}/body_composition/{last_composition.id}",
                json=update_data,
            )
            if response.status_code == 200:
                st.write("Body composition updated successfully.")
            else:
                st.write("Failed to update body composition.")

else:
    st.write("No body composition data to edit for the first user.")


if first_user_composition is None:
    sys.exit()


@dataclass
class WeightMeasurement:
    weight: float
    datetime: datetime
    estimated: bool = False


weight_measurements: list[WeightMeasurement] = []

for composition in first_user_composition:
    weight_measurements.append(
        WeightMeasurement(
            weight=composition.weight, datetime=composition.measure_date
        )
    )

first_day = first_user_composition[0].measure_date.date()
last_day = first_user_composition[-1].measure_date.date()
days_range = [
    first_day + timedelta(days=i)
    for i in range((last_day - first_day).days + 1)
]

previous_measurement = None
wm_generator = (wm for wm in weight_measurements)
for current_day in days_range:
    if current_day in [wm.datetime.date() for wm in weight_measurements]:
        previous_measurement = next(
            (wm for wm in wm_generator if wm.datetime.date() == current_day),
            None,
        )
        continue
    next_measurement = None
    for wm in weight_measurements:
        if wm.datetime.date() > current_day:
            next_measurement = wm
            break

    if previous_measurement and next_measurement:
        interpolated_weight = previous_measurement.weight + (
            next_measurement.weight - previous_measurement.weight
        ) * ((current_day - previous_measurement.datetime.date()).days) / (
            (
                next_measurement.datetime.date()
                - previous_measurement.datetime.date()
            ).days
        )
        weight_measurements.append(
            WeightMeasurement(
                weight=round(interpolated_weight, 2),
                datetime=datetime.combine(current_day, datetime.min.time()),
                estimated=True,
            )
        )
        weight_measurements.sort(key=lambda wm: wm.datetime)


y_min, y_max = 10, 25
df = pd.DataFrame(
    {
        "Weight": [wm.weight for wm in weight_measurements],
        "Datetime": [wm.datetime for wm in weight_measurements],
        "Estimated": [wm.estimated for wm in weight_measurements],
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
            scale=alt.Scale(domain=(df["Weight"].min(), df["Weight"].max())),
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
