import os

import streamlit as st
import httpx


from dotenv import load_dotenv

load_dotenv()

# API Base URL
API_HOST = os.getenv("API_HOST", "localhost")
API_PORT = os.getenv("API_PORT", "8000")
API_BASE = f"http://{API_HOST}:{API_PORT}"

def get_users():
    url = f"{API_BASE}/users/"
    response = httpx.get(url)

    if response.status_code == 200:
        return response.json()
    else:
        st.error(f"Failed to fetch users: {response.status_code}")
        return []
    
def get_user(user_id):
    url = f"{API_BASE}/users/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return response.json()
    else:
        st.error(f"Failed to fetch user {user_id}: {response.status_code}")
        return None
    
def get_body_measurements(user_id):
    url = f"{API_BASE}/body_measurements/user/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return response.json()
    else:
        st.error(f"Failed to fetch body measurements for user {user_id}: {response.status_code}")
        return None
    
def get_body_composition(user_id):
    url = f"{API_BASE}/body_composition/user/{user_id}"
    response = httpx.get(url)

    if response.status_code == 200:
        return response.json()
    else:
        st.error(f"Failed to fetch body composition for user {user_id}: {response.status_code}")
        return None
    
st.title("KGLOG dashboard")

users = get_users()
first_user = get_user(users[0]["id"]) if users else None
first_user_measurements = get_body_measurements(users[0]["id"]) if users else None
first_user_composition = get_body_composition(users[0]["id"]) if users else None

st.markdown("## First user")
st.json(first_user)

# Add text box for last body measurements
st.markdown("## Body Measurements")
last_measurement = first_user_measurements[-1] if first_user_measurements else None

if last_measurement:
    st.json(last_measurement)
else:
    st.write("No body measurements found for the first user.")

# Add text box for last body composition
st.markdown("## Body Composition")
last_composition = first_user_composition[-1] if first_user_composition else None

if last_composition:
    st.json(last_composition)
else:
    st.write("No body composition data found for the first user.")

