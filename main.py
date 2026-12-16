"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st
import io
import pyotp
import qrcode

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, reset_password

st.set_page_config(page_title="World Covid Hub", page_icon="🌍", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("🌍 World Covid Hub")

#a session state is a big box that allows us to keep the data when we are clicking a button.
if st.session_state["logged_in"]: #in a session, if we are successfully logged in, it will show the sentence below.
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.") #this will be written on the dashboard
    if st.button("Log out"): #if we press the button to log out, then we will log out and rerun the whole script
        log_out()
        st.rerun()
else: #if we are not logged in

    login_tab, register_tab = st.tabs(["Log in", "Register"]) #these are the 2 tabs

    with login_tab: #open the login tab

        if st.session_state.get("reset_done"):#.get() checks whether a message is waiting
            st.success(st.session_state.pop("reset_done")) #.pop() shows message and removes it, so it only appears once.


        with st.form("login_form"): #a form has been created with the title "login form"
            username = st.text_input("Username") #we will input our username, password
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in") 


        if submitted: #ok holds true or false; did the login work?
            ok, message = login_user(conn, username, password) #message holds a sentence from login_user: "Welcome back!" or "Wrong Username or password"
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
                
            else: #this runs when ok = False; hence username/ password was wrong
                st.error(message) #this shows wrong username or password 
                st.session_state["login_failed"] = True
                

        if st.session_state.get("login_failed"):
            if st.button("Forgot password?"):
                st.session_state["show_reset"] = True #another 'box' created to show password reset

        if st.session_state.get("show_reset"): #this means; look in the page's memory for the drawer labelled show_reset and tell me what's inside
            #.get is a shortcut that combines "check if it exists" and "read it" in one step
            with st.form("reset_form"): #a form is created to reset the password; with tells python that everything indented below this goes inside the form
                reset_username = st.text_input("Username")
                reset_newpassword = st.text_input("Enter new password", type= "password", help= "At least 8 characters, 1 capital letter, 1 number and 1 symbol (like ! or @)") 
                confirm_newpassword = st.text_input("Confirm new password", type="password")
                digit_code = st.text_input("Enter the 6 digit code from Microsoft authenticator app")
                reset_submitted = st.form_submit_button("Reset password")

            if reset_submitted:
                if reset_newpassword != confirm_newpassword:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = reset_password(conn, reset_username.strip(), digit_code.strip(), reset_newpassword)
                    if ok:
                        st.success(message)
                        st.session_state["show_reset"] = False
                        st.session_state["login_failed"] = False
                        st.session_state["reset_done"] = message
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

            new_password = st.text_input("Choose a password", type="password", help= "At least 8 characters, 1 capital letter, 1 number and 1 symbol (like ! or @)")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")



        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")

            elif not selected_value: #if they left selected value blank
                st.error ("Please select how you want to be reached.")
            elif contact == "Email" and "@" not in selected_value:
                st.error ("Please provide a valid email")
            elif contact == "Phone Number" and not any (v.isdigit() for v in selected_value): #isdigit() is a method built into python that checks whether a piece of text contains only digits. 
                st.error("Please provide a valid phone number") 

            else: #this is IMPORTANT! the form has 1 box ("selected value") BUT database has 2 columns (email and phone)
                email = "" #this sorts the value that the user has inputted into the right column
                phone = "" #they both start empty
                if contact == "Email":
                    email = selected_value
                else:
                    phone = selected_value #if we didn't write these lines, register_user wouldn't know whether selected_value is email or phone number

                ok, message = register_user(conn, new_name, new_password, first_name=first_name, last_name=last_name, email=email, phone=phone) #the orange one is the parameter from users.py, white one is variable from the form 
                if ok:
                    st.success(message)

                    #reads the new user's row from database
                    user= get_user(conn, new_name.strip())
                    secret = user[4] #user[4] is the totp_secret, the 5th column, 4th index (id, username, password_hash, role, totp_secret)

                    #steps below are the same steps from practice_otp_app; name=user[1] uses the real username instead of test3
                    uri = pyotp.TOTP(secret).provisioning_uri(name = user[1], issuer_name="World Covid Hub")
                    buffer = io.BytesIO()
                    qrcode.make(uri).save(buffer, format= 'PNG')
                    st.session_state["qr_image"] = buffer.getvalue()
    
                else:
                    st.error(message)

        if st.session_state.get("qr_image"):
            st.image(st.session_state["qr_image"])
            st.info("Scan this QR with Microsoft Authenticator now. Then go to the Log in tab.")

conn.close()