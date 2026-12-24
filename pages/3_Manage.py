import streamlit as st
import pandas as pd

from app_model.db import connect_database
from app_model.session import require_login
from app_model.records import (
    get_all_records,
    get_columns,
    add_record,
    update_record,
    delete_record,
)

require_login()

st.title("Manage Records")

conn = connect_database()

df = get_all_records(conn)
columns = get_columns(conn)

st.subheader("All Records")
st.dataframe(df, width="stretch")

st.divider()

tab1, tab2, tab3 = st.tabs(["Add Record", "Update Record", "Delete Record"])

with tab1:
    st.subheader("Add a New Record")

    with st.form("add_record_form"):
        new_data = {}

        for column in columns:
            if pd.api.types.is_integer_dtype(df[column]):
                new_data[column] = st.number_input(
                    column, value=0, step=1
                )
            elif pd.api.types.is_float_dtype(df[column]):
                new_data[column] = st.number_input(
                    column, value=0.0
                )
            else:
                new_data[column] = st.text_input(column)

        add_submitted = st.form_submit_button("Add Record")

    if add_submitted:
        try:
            add_record(conn, new_data)
            st.success("Record added successfully!")
            st.rerun()
        except Exception as error:
            st.error(str(error))

with tab2:
    st.subheader("Update an Existing Record")

    if not df.empty:
        row_id = st.selectbox(
            "Choose record ID",
            df["row_id"].tolist()
        )

        selected_row = df[df["row_id"] == row_id].iloc[0]

        column = st.selectbox("Choose column to update", columns)

        with st.form("update_record_form"):
            current_value = selected_row[column]

            if pd.api.types.is_integer_dtype(df[column]):
                new_value = st.number_input(
                    "New value",
                    value=int(current_value) if pd.notna(current_value) else 0,
                    step=1
                )
            elif pd.api.types.is_float_dtype(df[column]):
                new_value = st.number_input(
                    "New value",
                    value=float(current_value) if pd.notna(current_value) else 0.0
                )
            else:
                new_value = st.text_input(
                    "New value",
                    value=str(current_value)
                )

            update_submitted = st.form_submit_button("Update Record")

        if update_submitted:
            update_record(conn, row_id, column, new_value)
            st.success("Record updated successfully!")
            st.rerun()
    else:
        st.info("No records available to update.")

with tab3:
    st.subheader("Delete an Existing Record")

    if not df.empty:
        delete_id = st.selectbox(
            "Choose record to delete",
            df["row_id"].tolist(),
            key="delete_id"
        )

        with st.form("delete_record_form"):
            confirm_delete = st.checkbox("I confirm that I want to delete this record.")
            delete_submitted = st.form_submit_button("Delete Record")

        if delete_submitted:
            if confirm_delete:
                delete_record(conn, delete_id)
                st.success("Record deleted successfully!")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")
    else:
        st.info("No records available to delete.")

conn.close()
