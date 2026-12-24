import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import register_user, login_user

st.set_page_config(page_title="Repository Dashboard")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

conn = connect_database()
create_user_table(conn)

st.title("GitHub Repository Dashboard")

if st.session_state.logged_in:
    st.success(f"Welcome, {st.session_state.username}!")

    if st.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

else:
    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")

        if submitted:
            ok, message = login_user(conn, username, password)

            if ok:
                st.session_state.logged_in = True
                st.session_state.username = username.strip()
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    with tab2:
        with st.form("register_form"):
            new_username = st.text_input("Choose username")
            new_password = st.text_input("Choose password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")

        if registered:
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                ok, message = register_user(conn, new_username, new_password)

                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()
