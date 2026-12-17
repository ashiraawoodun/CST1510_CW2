"""
pages/5_Profile.py - Show the logged-in user's details.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.session import require_login
from app_model.users import User, get_user

st.set_page_config(page_title="Profile", page_icon="👤", layout="wide")
require_login()
conn = connect_database()
user = get_user(conn, st.session_state["username"])
conn.close()
profile = User.from_row(user)

st.title(f"👋 Welcome, {profile.first_name}!")

with st.container(border=True):
    st.subheader("Your details", divider="blue")
    left, right =st.columns(2)

    with left:
        st.write("**Username:**", profile.username)
        st.write("**First name:**", profile.first_name)
        st.write("**Last name:**", profile.last_name)

    with right:
        st.write("**Email:**", profile.email or "-")
        st.write("**Phone:**", profile.phone or "-")
        st.write("**Role:**")
        st.badge(profile.role, color="green")
