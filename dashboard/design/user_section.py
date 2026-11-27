import os

import httpx
import streamlit as st
from dotenv import load_dotenv

from entities.user import User

load_dotenv()

API_HOST = os.getenv("API_HOST", "api")
API_PORT = os.getenv("API_PORT", "8001")
API_BASE = f"http://{API_HOST}:{API_PORT}"


class UserSection:
    def __init__(self):
        self.users = self.get_users()

    def get_users(self) -> list[User]:
        url = f"{API_BASE}/users/"
        response = httpx.get(url)

        if response.status_code == 200:
            return [User(**user) for user in response.json()]
        else:
            st.error(f"Failed to fetch users: {response.status_code}")
            return []

    def get_user(self, user_id) -> User | None:
        url = f"{API_BASE}/users/{user_id}"
        response = httpx.get(url)

        if response.status_code == 200:
            return User(**response.json())
        else:
            st.error(f"Failed to fetch user {user_id}: {response.status_code}")
            return None

    def select_user(self):
        st.markdown("## Select user")
        selected_user_id = st.selectbox(
            "Select a user",
            options=[user.id for user in self.users],
            format_func=lambda user_id: next(
                (user.username for user in self.users if user.id == user_id),
                str(user_id),
            ),
        )
        return self.get_user(selected_user_id) if selected_user_id else None
