"""
pages/5_Profile.py - Show the logged-in user's details.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.session import require_login
from app_model.users import get_user

st.set_page_config(page_title="Profile", page_icon="👤", layout="wide")
require_login()
conn = connect_database()
user = get_user(conn, st.session_state["username"])
conn.close()

st.title(f"👋 Welcome, {user[5]}!")


with st.container(border=True):
    st.subheader("Your details", divider="blue")
    left, right =st.columns(2)

    with left:
        st.write("**Username:**", user[1])
        st.write("**First name:**", user[5])   
        st.write("**Last name:**", user[6])

    with right:
        st.write(f"**Email:** {user[7] or '-'}")
        st.write(f"**Phone:** {user[8] or '-'}")
        st.write("**Role:**")
        st.badge(user[3], color="green")
    
