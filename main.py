"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("CST1510 Data App")

#a session state is a big box that allows us to keep the data when we are clicking a button.
if st.session_state["logged_in"]: #in a session, if we are successfully logged in, it will show the sentence below.
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.") #this will be written on the dashboard
    if st.button("Log out"): #if we press the button to log out, then we will log out and rerun the whole script
        log_out()
        st.rerun()
else: #if we are not logged in, we go back to the menu
    login_tab, register_tab = st.tabs(["Log in", "Register"]) #these are the 2 tabs
    with login_tab: #open the login tab
        with st.form("login_form"): #a form has been created with the title "login form"
            username = st.text_input("Username") #we will input our username, password
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in") 
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)


    with register_tab:
        with st.form("register_form"):
            first_name = st.text_input("First Name")
            last_name = st.text_input("Last Name")
            new_name = st.text_input("Choose a username")
            contact = st.selectbox("How do you want to be reached?", ["Email", "Phone Number"])
            selected = st.form_submit_button("Selected")

           
            if contact == "Email":
                selected_value = st.text_input("Enter your Email")
            
            else:
                selected_value = st.text_input("Enter your phone number")


            #new_mail = st.text_input("Choose an email")
            #confirm_mail = YOU INPUT THE OTP THATS SENT TO THAT EMAIL
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")

                    
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")

            elif not selected_value: #if they left selected value blank
                st.error ("Please select how you want to be reached.")

            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)


conn.close()